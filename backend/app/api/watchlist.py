
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..db.database import get_db
from ..models import Anime, Watchlist, User
from ..schemas.watchlist import (
    WatchlistItemResponse,
    WatchlistStatusUpdate,
)
from .auth import get_current_user


router = APIRouter(
    prefix="/api/watchlist",
    tags=["Watchlist"],
)


def format_watchlist_item(item: Watchlist, anime: Anime):
    return {
        "id": item.id,
        "anime_id": anime.id,
        "title": anime.title,
        "image_url": anime.image_url,
        "score": anime.score,
        "status": item.status,
        "added_at": item.added_at,
    }


@router.post(
    "/{anime_id}",
    response_model=WatchlistItemResponse,
    status_code=status.HTTP_201_CREATED,
)
def add_to_watchlist(
    anime_id: int,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
):
    anime = db.get(Anime, anime_id)

    if anime is None:
        raise HTTPException(
            status_code=404,
            detail="Anime not found",
        )

    existing = db.scalar(
        select(Watchlist).where(
            Watchlist.user_id == current_user.id,
            Watchlist.anime_id == anime_id,
        )
    )

    if existing:
        raise HTTPException(
            status_code=409,
            detail="Anime is already in your watchlist",
        )

    item = Watchlist(
        user_id=current_user.id,
        anime_id=anime_id,
        status="PLANNING",
    )

    db.add(item)
    db.commit()
    db.refresh(item)

    return format_watchlist_item(item, anime)


@router.get(
    "",
    response_model=list[WatchlistItemResponse],
)
def get_watchlist(
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
):
    results = db.execute(
        select(Watchlist, Anime)
        .join(Anime, Watchlist.anime_id == Anime.id)
        .where(Watchlist.user_id == current_user.id)
        .order_by(Watchlist.added_at.desc())
    ).all()

    return [
        format_watchlist_item(item, anime)
        for item, anime in results
    ]


@router.patch(
    "/{anime_id}",
    response_model=WatchlistItemResponse,
)
def update_watchlist_status(
    anime_id: int,
    data: WatchlistStatusUpdate,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
):
    item = db.scalar(
        select(Watchlist).where(
            Watchlist.user_id == current_user.id,
            Watchlist.anime_id == anime_id,
        )
    )

    if item is None:
        raise HTTPException(
            status_code=404,
            detail="Anime not found in your watchlist",
        )

    anime = db.get(Anime, anime_id)

    item.status = data.status
    db.commit()
    db.refresh(item)

    return format_watchlist_item(item, anime)


@router.delete(
    "/{anime_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def remove_from_watchlist(
    anime_id: int,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
):
    item = db.scalar(
        select(Watchlist).where(
            Watchlist.user_id == current_user.id,
            Watchlist.anime_id == anime_id,
        )
    )

    if item is None:
        raise HTTPException(
            status_code=404,
            detail="Anime not found in your watchlist",
        )

    db.delete(item)
    db.commit()

    return None
