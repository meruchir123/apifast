
import sys
from pathlib import Path

import pandas as pd
from sqlalchemy import text

# Make backend imports work when launched from project root.
BACKEND_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND_DIR))

from app.db.database import engine
from app.services.pipeline_logger import (
    start_pipeline_run,
    finish_pipeline_run,
)


# Project paths
PROJECT_ROOT = Path(__file__).resolve().parents[2]
EXPORT_DIR = PROJECT_ROOT / "data" / "gold_exports"

TABLES = [
    "gold_overview",
    "gold_genre_metrics",
    "gold_yearly_metrics",
    "gold_score_distribution",
]

SCHEMA = "analytics"


def load_gold_tables():

    run_id = None
    total_records = 0

    try:
        # Start monitoring
        run_id = start_pipeline_run(
            stage="postgres_load"
        )

        print("PostgreSQL loading started.")
        print("Pipeline run ID:", run_id)

        if not EXPORT_DIR.exists():
            raise FileNotFoundError(
                f"Export directory not found: {EXPORT_DIR}"
            )

        # Create analytics schema
        with engine.begin() as connection:
            connection.execute(
                text(f'CREATE SCHEMA IF NOT EXISTS "{SCHEMA}"')
            )

        for table_name in TABLES:

            csv_path = EXPORT_DIR / f"{table_name}.csv"

            if not csv_path.exists():
                raise FileNotFoundError(
                    f"Missing CSV file: {csv_path}"
                )

            df = pd.read_csv(csv_path)

            if df.empty:
                raise ValueError(
                    f"{table_name}.csv is empty. "
                    "Refusing to replace the existing table."
                )

            # Replace only the Gold analytics table
            df.to_sql(
                name=table_name,
                con=engine,
                schema=SCHEMA,
                if_exists="replace",
                index=False,
                method="multi",
                chunksize=500,
            )

            rows = len(df)
            total_records += rows

            print(
                f"Loaded {table_name}: {rows} rows, "
                f"{len(df.columns)} columns"
            )

        # Mark execution successful
        finish_pipeline_run(
            run_id=run_id,
            status="success",
            records_processed=total_records,
        )

        print("\nAll Gold tables loaded successfully!")
        print("Total records loaded:", total_records)

    except Exception as exc:

        if run_id is not None:
            try:
                finish_pipeline_run(
                    run_id=run_id,
                    status="failed",
                    records_processed=total_records,
                    error_message=(
                        f"{type(exc).__name__}: {exc}"
                    )[:5000],
                )
            except Exception as logging_error:
                print(
                    "WARNING: Could not record failure:",
                    logging_error,
                )

        raise


if __name__ == "__main__":
    load_gold_tables()

