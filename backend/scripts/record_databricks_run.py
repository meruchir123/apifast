
import argparse
import sys

from datetime import datetime, timezone, timedelta
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND_DIR))

from app.db.database import SessionLocal
from app.models.pipeline_run import PipelineRun


def record_run(status, records, duration, batch_id, error):
    if duration < 0 or records < 0:
        raise ValueError("Duration and records cannot be negative.")

    completed_at = datetime.now(timezone.utc)
    started_at = completed_at - timedelta(seconds=duration)

    db = SessionLocal()

    try:
        run = PipelineRun(
            stage="databricks",
            status=status,
            batch_id=batch_id,
            started_at=started_at,
            completed_at=completed_at,
            duration_seconds=duration,
            records_processed=records,
            error_message=error if status == "failed" else None,
        )

        db.add(run)
        db.commit()
        db.refresh(run)

        print("Databricks execution recorded successfully.")
        print("Run ID:", run.id)
        print("Status:", run.status)
        print("Records processed:", run.records_processed)

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Record a completed AniVerse Databricks run."
    )

    parser.add_argument(
        "--status",
        choices=["success", "failed"],
        required=True,
    )

    parser.add_argument("--records", type=int, required=True)
    parser.add_argument("--duration-seconds", type=int, required=True)
    parser.add_argument("--batch-id", default=None)
    parser.add_argument("--error", default=None)

    args = parser.parse_args()

    if args.status == "failed" and not args.error:
        parser.error("--error is required when status is failed")

    record_run(
        status=args.status,
        records=args.records,
        duration=args.duration_seconds,
        batch_id=args.batch_id,
        error=args.error,
    )
