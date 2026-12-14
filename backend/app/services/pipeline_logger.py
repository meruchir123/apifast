
from datetime import datetime, timezone

from app.db.database import SessionLocal
from app.models.pipeline_run import PipelineRun


def start_pipeline_run(stage: str, batch_id: str | None = None) -> int:
    """
    Create a new pipeline execution record.
    Returns the database run ID.
    """

    db = SessionLocal()

    try:
        run = PipelineRun(
            stage=stage,
            batch_id=batch_id,
            status="running",
            started_at=datetime.now(timezone.utc),
            records_processed=0,
        )

        db.add(run)
        db.commit()
        db.refresh(run)

        return run.id

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


def finish_pipeline_run(
    run_id: int,
    status: str,
    records_processed: int = 0,
    error_message: str | None = None,
) -> None:
    """
    Update an existing pipeline execution.
    Status must be success or failed.
    """

    if status not in ("success", "failed"):
        raise ValueError("Status must be 'success' or 'failed'")

    db = SessionLocal()

    try:
        run = db.query(PipelineRun).filter(
            PipelineRun.id == run_id
        ).first()

        if run is None:
            raise ValueError(f"Pipeline run {run_id} was not found")

        completed_at = datetime.now(timezone.utc)

        started_at = run.started_at

        # Handle databases that return timezone-naive datetimes.
        if started_at.tzinfo is None:
            started_at = started_at.replace(tzinfo=timezone.utc)

        duration = int(
            (completed_at - started_at).total_seconds()
        )

        run.status = status
        run.completed_at = completed_at
        run.duration_seconds = max(duration, 0)
        run.records_processed = max(records_processed, 0)
        run.error_message = error_message

        db.commit()

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()
