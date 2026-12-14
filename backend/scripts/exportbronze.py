
import argparse
import json
import sys
import time
import uuid

from datetime import datetime, timezone
from pathlib import Path

import httpx

# Make the backend app importable when this script is run
# from the AniVerse project root.
BACKEND_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND_DIR))

from app.services.pipeline_logger import (
    start_pipeline_run,
    finish_pipeline_run,
)

ANILIST_URL = "https://graphql.anilist.co"

QUERY = """
query ($page: Int, $perPage: Int) {
  Page(page: $page, perPage: $perPage) {
    pageInfo {
      hasNextPage
    }
    media(type: ANIME, sort: POPULARITY_DESC) {
      id
      title {
        romaji
        english
        native
      }
      description(asHtml: false)
      format
      status
      episodes
      duration
      averageScore
      meanScore
      popularity
      favourites
      season
      seasonYear
      countryOfOrigin
      isAdult
      coverImage {
        large
      }
      bannerImage
      siteUrl
      updatedAt
      genres
    }
  }
}
"""


def fetch_page(client, page, per_page):
    for attempt in range(1, 6):
        try:
            response = client.post(
                ANILIST_URL,
                json={
                    "query": QUERY,
                    "variables": {
                        "page": page,
                        "perPage": per_page,
                    },
                },
            )

            if response.status_code == 429:
                wait = float(
                    response.headers.get(
                        "Retry-After",
                        10 * attempt,
                    )
                )

                if attempt == 5:
                    response.raise_for_status()

                print(f"Rate limited. Waiting {wait}s.")
                time.sleep(wait)
                continue

            response.raise_for_status()

            payload = response.json()

            if payload.get("errors"):
                raise RuntimeError(payload["errors"])

            return payload["data"]["Page"]

        except (httpx.TimeoutException, httpx.NetworkError):
            if attempt == 5:
                raise

            wait = 2 * attempt
            print(f"Retrying in {wait}s...")
            time.sleep(wait)

    raise RuntimeError(f"Failed to fetch page {page}")


def export_data(max_pages, per_page):
    project_root = Path(__file__).resolve().parents[2]

    output_dir = project_root / "data" / "bronze"
    output_dir.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now(timezone.utc)
    batch_id = str(uuid.uuid4())

    filename = (
        f"anime_raw_{timestamp.strftime('%Y%m%d_%H%M%S')}.jsonl"
    )

    output_file = output_dir / filename
    total_records = 0

    run_id = None

    try:
        # Record actual extraction start.
        run_id = start_pipeline_run(
            stage="extraction",
            batch_id=batch_id,
        )

        print(f"Pipeline run started. Run ID: {run_id}")
        print(f"Batch ID: {batch_id}")

        with httpx.Client(timeout=30) as client:
            with output_file.open("w", encoding="utf-8") as file:

                for page in range(1, max_pages + 1):
                    print(f"Fetching page {page}...")

                    result = fetch_page(
                        client,
                        page,
                        per_page,
                    )

                    for anime in result["media"]:
                        record = {
                            "source_id": anime["id"],
                            "payload": anime,
                            "source_updated_at": anime.get("updatedAt"),
                            "ingested_at": datetime.now(
                                timezone.utc
                            ).isoformat(),
                            "batch_id": batch_id,
                            "page_number": page,
                        }

                        file.write(
                            json.dumps(
                                record,
                                ensure_ascii=False,
                            ) + "\n"
                        )

                        total_records += 1

                    print(
                        f"Page {page}: "
                        f"{len(result['media'])} records exported."
                    )

                    if not result["pageInfo"]["hasNextPage"]:
                        break

                    time.sleep(2.1)

        # Mark success only after the JSONL file is closed.
        finish_pipeline_run(
            run_id=run_id,
            status="success",
            records_processed=total_records,
        )

        print("\nExport completed.")
        print(f"Batch ID: {batch_id}")
        print(f"Total records: {total_records}")
        print(f"Output: {output_file}")
        print(f"Pipeline run ID: {run_id}")

        return {
            "batch_id": batch_id,
            "records_processed": total_records,
            "output_file": str(output_file),
            "run_id": run_id,
        }

    except Exception as exc:

        # Record failure while preserving the original exception.
        if run_id is not None:
            try:
                finish_pipeline_run(
                    run_id=run_id,
                    status="failed",
                    records_processed=total_records,
                    error_message=f"{type(exc).__name__}: {exc}"[:5000],
                )
            except Exception as logging_error:
                print(
                    "WARNING: Could not save pipeline failure:",
                    logging_error,
                )

        print(f"\nExtraction failed: {exc}")
        raise


if __name__ == "__main__":
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--pages",
        type=int,
        default=2,
    )

    parser.add_argument(
        "--per-page",
        type=int,
        default=25,
    )

    args = parser.parse_args()

    export_data(args.pages, args.per_page)
