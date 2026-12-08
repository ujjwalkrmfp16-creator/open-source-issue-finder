import logging
import sys
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Query, Path

from app.database import (
    init_db,
    add_bookmark,
    get_bookmarks,
    delete_bookmark,
)
from app.github_client import search_issues, GitHubAPIError
from app.recommender import recommend_issues
from app.schemas import BookmarkCreate
from app.config import validate_config


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)],
)

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting Open Source Issue Finder API")

    validate_config()
    init_db()

    logger.info("Application startup completed successfully")

    yield

    logger.info("Shutting down Open Source Issue Finder API")


app = FastAPI(
    title="Open Source Issue Finder API",
    description="Find beginner-friendly GitHub issues, get skill-based recommendations, and save issues.",
    version="1.1.0",
    lifespan=lifespan,
)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/issues")
def issues(
    language: str | None = Query(None, max_length=50),
    label: str = Query("good first issue", min_length=1, max_length=100),
    keywords: str | None = Query(None, max_length=200),
    sort: str = Query("updated", pattern="^(created|updated|comments)$"),
    order: str = Query("desc", pattern="^(asc|desc)$"),
    per_page: int = Query(20, ge=1, le=30),
    page: int = Query(1, ge=1, le=10),
):
    try:
        return search_issues(
            language, label, keywords, sort, order, per_page, page
        )
    except GitHubAPIError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc


@app.get("/recommendations")
def recommendations(
    skills: list[str] = Query(
        ...,
        min_length=1,
        max_length=10,
        description="Repeat this parameter for each skill, e.g. ?skills=Python&skills=Java",
    ),
    label: str = Query("good first issue", min_length=1, max_length=100),
    keywords: str | None = Query(None, max_length=200),
    per_page: int = Query(10, ge=1, le=30),
    page: int = Query(1, ge=1, le=10),
):
    if any(not skill.strip() or len(skill) > 50 for skill in skills):
        raise HTTPException(
            status_code=422,
            detail="Each skill must contain 1 to 50 characters.",
        )

    try:
        return recommend_issues(skills, label, keywords, per_page, page)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except GitHubAPIError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc


@app.get("/bookmarks")
def bookmarks():
    return get_bookmarks()


@app.post("/bookmarks", status_code=201)
def create_bookmark(bookmark: BookmarkCreate):
    return add_bookmark(bookmark)


@app.delete("/bookmarks/{github_id}")
def remove_bookmark(
    github_id: int = Path(..., gt=0)
):
    if not delete_bookmark(github_id):
        raise HTTPException(status_code=404, detail="Bookmark not found")

    return {"deleted": True, "github_id": github_id}
