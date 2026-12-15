from contextlib import asynccontextmanager

from fastapi import FastAPI

from .db.database import create_tables, test_connection

from app.api.analytics import router as analytics_router

from app.api.anime import router as anime_router

from app.api.auth import router as auth_router

from app.api.watchlist import router as watchlist_router

from app.api.pipeline import router as pipeline_router

import os

from fastapi.middleware.cors import CORSMiddleware
@asynccontextmanager
async def lifespan(app: FastAPI):
    create_tables()
    yield

app = FastAPI(title="AniVerse API", version="0.1.0", lifespan=lifespan)

app.include_router(analytics_router)
app.include_router(anime_router)
app.include_router(auth_router)
app.include_router(watchlist_router)
app.include_router(pipeline_router)

frontend_url = os.getenv("FRONTEND_URL", "")

allowed_origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
]

if frontend_url:
    allowed_origins.append(frontend_url.rstrip("/"))

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_origin_regex=r"http://(localhost|127\.0\.0\.1|192\.168(?:\.\d{1,3}){2}|10(?:\.\d{1,3}){3}|172\.(?:1[6-9]|2\d|3[01])(?:\.\d{1,3}){2}):5173",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
def health_check():
    try:
        database = test_connection()
        return {
            "status": "healthy",
            "database": database,
        }
    except Exception:
        return {
            "status": "unhealthy",
            "database": "unavailable",
        }