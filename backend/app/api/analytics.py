
from fastapi import APIRouter, Depends, Query
from sqlalchemy import case, distinct, func, select, text
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.models import Anime, Genre

router = APIRouter(prefix="/api/analytics", tags=["Analytics"])


# Helper: safely convert numeric values
def safe_float(value, digits=2):
    if value is None:
        return None
    return round(float(value), digits)


# 1. Overall dashboard KPIs - Gold + operational PostgreSQL
@router.get("/overview")
def get_overview(db: Session = Depends(get_db)):

    result = db.execute(
        text("""
            SELECT
                total_anime,
                average_score,
                rated_anime,
                unrated_anime,
                average_popularity,
                score_coverage_pct
            FROM analytics.gold_overview
            LIMIT 1
        """)
    ).mappings().first()

    if result is None:
        return {
            "total_anime": 0,
            "average_score": None,
            "total_genres": 0,
            "adult_anime_count": 0,
        }

    total_genres = db.execute(
        text("SELECT COUNT(*) FROM analytics.gold_genre_metrics")
    ).scalar() or 0

    adult_count = db.scalar(
        select(func.count())
        .select_from(Anime)
        .where(Anime.is_adult.is_(True))
    ) or 0

    return {
        "total_anime": result["total_anime"] or 0,
        "average_score": safe_float(result["average_score"]),
        "total_genres": total_genres,
        "adult_anime_count": adult_count,
    }


# 2. Number of anime in each genre - Gold
@router.get("/genres")
def get_genre_distribution(db: Session = Depends(get_db)):

    results = db.execute(
        text("""
            SELECT genre, anime_count
            FROM analytics.gold_genre_metrics
            ORDER BY anime_count DESC
        """)
    ).mappings().all()

    return [
        {
            "genre": row["genre"],
            "anime_count": row["anime_count"],
        }
        for row in results
    ]


# 3. Distribution of anime scores - Gold
@router.get("/ratings")
def get_rating_distribution(db: Session = Depends(get_db)):

    results = db.execute(
        text("""
            SELECT score_category, anime_count
            FROM analytics.gold_score_distribution
            ORDER BY
                CASE score_category
                    WHEN 'Very Low' THEN 1
                    WHEN 'Low' THEN 2
                    WHEN 'Average' THEN 3
                    WHEN 'Good' THEN 4
                    WHEN 'Excellent' THEN 5
                    ELSE 6
                END
        """)
    ).mappings().all()

    return [
        {
            "score_range": row["score_category"],
            "anime_count": row["anime_count"],
        }
        for row in results
    ]


# 4. Anime catalog trends by year - Gold
@router.get("/trends")
def get_yearly_trends(db: Session = Depends(get_db)):

    results = db.execute(
        text("""
            SELECT
                season_year,
                anime_count,
                average_score
            FROM analytics.gold_yearly_metrics
            ORDER BY season_year
        """)
    ).mappings().all()

    return [
        {
            "year": row["season_year"],
            "anime_count": row["anime_count"],
            "average_score": safe_float(row["average_score"]),
        }
        for row in results
    ]


# 5. Anime count by format - Existing operational PostgreSQL
@router.get("/formats")
def get_format_distribution(db: Session = Depends(get_db)):

    results = db.execute(
        select(
            Anime.anime_format,
            func.count(Anime.id).label("anime_count"),
        )
        .where(Anime.anime_format.is_not(None))
        .group_by(Anime.anime_format)
        .order_by(func.count(Anime.id).desc())
    ).all()

    return [
        {"format": anime_format, "anime_count": count}
        for anime_format, count in results
    ]


# 6. Highest-rated anime - Existing operational PostgreSQL
@router.get("/top-rated")
def get_top_rated(
    limit: int = Query(default=10, ge=1, le=50),
    db: Session = Depends(get_db),
):

    results = db.scalars(
        select(Anime)
        .where(Anime.score.is_not(None))
        .order_by(
            Anime.score.desc(),
            Anime.popularity.desc().nullslast()
        )
        .limit(limit)
    ).all()

    return [
        {
            "id": anime.id,
            "source_id": anime.source_id,
            "title": anime.title,
            "title_english": anime.title_english,
            "score": anime.score,
            "popularity": anime.popularity,
            "image_url": anime.image_url,
            "year": anime.season_year,
            "format": anime.anime_format,
        }
        for anime in results
    ]


# 7. Most popular anime - Existing operational PostgreSQL
@router.get("/popularity")
def get_popular_anime(
    limit: int = Query(default=10, ge=1, le=50),
    db: Session = Depends(get_db),
):

    results = db.scalars(
        select(Anime)
        .where(Anime.popularity.is_not(None))
        .order_by(Anime.popularity.desc())
        .limit(limit)
    ).all()

    return [
        {
            "id": anime.id,
            "source_id": anime.source_id,
            "title": anime.title,
            "score": anime.score,
            "popularity": anime.popularity,
            "favourites": anime.favourites,
            "image_url": anime.image_url,
        }
        for anime in results
    ]


# 8. Average score for each genre - Gold
@router.get("/genre-scores")
def get_genre_scores(db: Session = Depends(get_db)):

    results = db.execute(
        text("""
            SELECT
                genre,
                anime_count,
                average_score
            FROM analytics.gold_genre_metrics
            WHERE average_score IS NOT NULL
            ORDER BY average_score DESC
        """)
    ).mappings().all()

    return [
        {
            "genre": row["genre"],
            "anime_count": row["anime_count"],
            "average_score": safe_float(row["average_score"]),
        }
        for row in results
    ]
