
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict


WatchStatus = Literal[
    "PLANNING",
    "WATCHING",
    "COMPLETED",
    "DROPPED",
]


class WatchlistStatusUpdate(BaseModel):
    status: WatchStatus


class WatchlistItemResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    anime_id: int
    title: str
    image_url: str | None
    score: float | None
    status: WatchStatus
    added_at: datetime
