
from datetime import datetime, timezone, timedelta

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.models.pipeline_run import PipelineRun

router = APIRouter(prefix="/api/pipeline", tags=["Pipeline"])


PIPELINE_STAGES = [
    {
        "id": "extraction",
        "label": "AniList Extraction",
        "sublabel": "API to JSONL",
    },
    {
        "id": "databricks",
        "label": "Databricks",
        "sublabel": "Bronze → Silver → Gold",
    },
    {
        "id": "postgres_load",
        "label": "PostgreSQL",
        "sublabel": "Gold analytics loading",
    },
]



def format_duration(seconds):
    if seconds is None:
        return "—"

    if seconds < 60:
        return f"{seconds}s"

    minutes = seconds // 60
    remaining_seconds = seconds % 60

    if minutes < 60:
        return f"{minutes}m {remaining_seconds}s"

    hours = minutes // 60
    remaining_minutes = minutes % 60
    return f"{hours}h {remaining_minutes}m"


def format_datetime(value):
    if value is None:
        return "—"

    return value.strftime("%d %b %Y, %I:%M %p")


@router.get("/status")
def get_pipeline_status(db: Session = Depends(get_db)):
    nodes = []

    for stage in PIPELINE_STAGES:
        latest_run = (
            db.query(PipelineRun)
            .filter(PipelineRun.stage == stage["id"])
            .order_by(PipelineRun.started_at.desc())
            .first()
        )

        status = latest_run.status if latest_run else "pending"

        if status not in ["success", "running", "failed"]:
            status = "pending"

        nodes.append({
            **stage,
            "status": status,
        })

    return nodes


@router.get("/runs")
def get_pipeline_runs(db: Session = Depends(get_db)):
    runs = (
        db.query(PipelineRun)
        .order_by(PipelineRun.started_at.desc())
        .limit(50)
        .all()
    )

    return [
        {
            "id": run.id,
            "dagName": run.stage,
            "status": run.status,
            "startTime": format_datetime(run.started_at),
            "duration": format_duration(run.duration_seconds),
            "recordsProcessed": run.records_processed or 0,
        }
        for run in runs
    ]


@router.get("/stats")
def get_pipeline_stats(db: Session = Depends(get_db)):
    now = datetime.now(timezone.utc)
    today_start = now.replace(
        hour=0, minute=0, second=0, microsecond=0
    )

    today_runs = (
        db.query(PipelineRun)
        .filter(PipelineRun.started_at >= today_start)
        .all()
    )

    failed_today = sum(
        1 for run in today_runs if run.status == "failed"
    )

    successful_today = sum(
        1 for run in today_runs if run.status == "success"
    )

    total_runs_today = len(today_runs)

    success_rate = (
        round(successful_today / total_runs_today * 100, 1)
        if total_runs_today else 0
    )

    total_records_today = sum(
        run.records_processed or 0 for run in today_runs
    )

    completed_durations = [
        run.duration_seconds
        for run in today_runs
        if run.duration_seconds is not None
    ]

    avg_duration_seconds = (
        round(sum(completed_durations) / len(completed_durations))
        if completed_durations else None
    )

    last_successful = (
        db.query(PipelineRun)
        .filter(PipelineRun.status == "success")
        .order_by(PipelineRun.completed_at.desc())
        .first()
    )

    return {
        "lastSuccessful": (
            format_datetime(last_successful.completed_at)
            if last_successful else "Never"
        ),
        "failedToday": failed_today,
        "totalRecordsToday": total_records_today,
        "avgDuration": format_duration(avg_duration_seconds),
        "successRate": success_rate,
    }
