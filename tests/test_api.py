import pytest
from app import database
from fastapi.testclient import TestClient
from unittest.mock import patch

from app.main import app, GitHubAPIError


@pytest.fixture
def client(monkeypatch, tmp_path):
    # Use a temporary database for testing.
    test_db = tmp_path / "test_bookmarks.db"
    monkeypatch.setattr(database, "DATABASE_PATH", str(test_db))

    # Initialize the temporary database.
    monkeypatch.setattr("app.main.init_db", database.init_db)

    with TestClient(app) as test_client:
        yield test_client


def test_health_endpoint(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_issues_endpoint(client):
    mock_data = {
        "total_count": 1,
        "incomplete_results": False,
        "page": 1,
        "per_page": 10,
        "query": "is:issue is:open",
        "items": [
            {
                "id": 101,
                "title": "Add Python documentation",
                "repository": "example/project",
            }
        ],
    }

    with patch("app.main.search_issues", return_value=mock_data):
        response = client.get(
            "/issues",
            params={"language": "Python", "per_page": 10},
        )

    assert response.status_code == 200
    assert response.json()["total_count"] == 1
    assert response.json()["items"][0]["title"] == "Add Python documentation"


def test_issues_endpoint_github_error(client):
    with patch(
        "app.main.search_issues",
        side_effect=GitHubAPIError("GitHub API unavailable"),
    ):
        response = client.get("/issues")

    assert response.status_code == 502
    assert response.json()["detail"] == "GitHub API unavailable"


def test_issues_endpoint_invalid_sort(client):
    response = client.get(
        "/issues",
        params={"sort": "invalid"},
    )

    assert response.status_code == 422


def test_issues_endpoint_invalid_page(client):
    response = client.get(
        "/issues",
        params={"page": 0},
    )

    assert response.status_code == 422


def test_recommendations_endpoint(client):
    mock_data = {
        "total_count": 1,
        "items": [
            {
                "id": 201,
                "title": "Improve Python documentation",
                "recommendation_score": 90,
            }
        ],
    }

    with patch(
        "app.main.recommend_issues",
        return_value=mock_data,
    ) as mock_recommend:
        response = client.get(
            "/recommendations",
            params=[
                ("skills", "Python"),
                ("skills", "FastAPI"),
            ],
        )

    assert response.status_code == 200
    assert response.json()["total_count"] == 1
    assert response.json()["items"][0]["id"] == 201

    mock_recommend.assert_called_once_with(
        ["Python", "FastAPI"],
        "good first issue",
        None,
        10,
        1,
    )


def test_recommendations_missing_skills(client):
    response = client.get("/recommendations")

    assert response.status_code == 422


def test_recommendations_github_error(client):
    with patch(
        "app.main.recommend_issues",
        side_effect=GitHubAPIError("GitHub API unavailable"),
    ):
        response = client.get(
            "/recommendations",
            params={"skills": "Python"},
        )

    assert response.status_code == 502
    assert response.json()["detail"] == "GitHub API unavailable"

def test_create_bookmark(client):
    bookmark = {
        "github_id": 101,
        "title": "Add Python documentation",
        "html_url": "https://github.com/example/project/issues/1",
        "repository": "example/project",
        "number": 1,
    }

    response = client.post("/bookmarks", json=bookmark)

    assert response.status_code == 201
    assert response.json()["github_id"] == 101
    assert response.json()["title"] == "Add Python documentation"


def test_get_bookmarks(client):
    bookmark = {
        "github_id": 102,
        "title": "Improve README",
        "html_url": "https://github.com/example/project/issues/2",
        "repository": "example/project",
        "number": 2,
    }

    client.post("/bookmarks", json=bookmark)

    response = client.get("/bookmarks")

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["github_id"] == 102


def test_delete_bookmark(client):
    bookmark = {
        "github_id": 103,
        "title": "Fix Python bug",
        "html_url": "https://github.com/example/project/issues/3",
        "repository": "example/project",
        "number": 3,
    }

    client.post("/bookmarks", json=bookmark)

    response = client.delete("/bookmarks/103")

    assert response.status_code == 200
    assert response.json() == {
        "deleted": True,
        "github_id": 103,
    }

    assert client.get("/bookmarks").json() == []


def test_delete_nonexistent_bookmark(client):
    response = client.delete("/bookmarks/999")

    assert response.status_code == 404
    assert response.json()["detail"] == "Bookmark not found"


def test_update_existing_bookmark(client):
    bookmark = {
        "github_id": 104,
        "title": "Old title",
        "html_url": "https://github.com/example/project/issues/4",
        "repository": "example/project",
        "number": 4,
    }

    client.post("/bookmarks", json=bookmark)

    bookmark["title"] = "Updated title"

    response = client.post("/bookmarks", json=bookmark)

    assert response.status_code == 201
    assert response.json()["title"] == "Updated title"

    saved = client.get("/bookmarks").json()

    assert len(saved) == 1
    assert saved[0]["title"] == "Updated title"


# API input validation tests

def test_issues_rejects_long_language(client):
    response = client.get(
        "/issues",
        params={"language": "P" * 51},
    )

    assert response.status_code == 422


def test_issues_rejects_long_label(client):
    response = client.get(
        "/issues",
        params={"label": "L" * 101},
    )

    assert response.status_code == 422


def test_issues_rejects_long_keywords(client):
    response = client.get(
        "/issues",
        params={"keywords": "K" * 201},
    )

    assert response.status_code == 422


def test_recommendations_rejects_more_than_ten_skills(client):
    response = client.get(
        "/recommendations",
        params=[("skills", f"Skill{i}") for i in range(11)],
    )

    assert response.status_code == 422


def test_recommendations_rejects_long_skill(client):
    response = client.get(
        "/recommendations",
        params={"skills": "S" * 51},
    )

    assert response.status_code == 422


def test_recommendations_rejects_empty_skill(client):
    response = client.get(
        "/recommendations",
        params={"skills": "   "},
    )

    assert response.status_code == 422


def test_create_bookmark_rejects_empty_title(client):
    bookmark = {
        "github_id": 105,
        "title": "",
        "html_url": "https://github.com/example/project/issues/5",
        "repository": "example/project",
        "number": 5,
    }

    response = client.post("/bookmarks", json=bookmark)

    assert response.status_code == 422


def test_create_bookmark_rejects_negative_github_id(client):
    bookmark = {
        "github_id": -1,
        "title": "Test issue",
        "html_url": "https://github.com/example/project/issues/5",
        "repository": "example/project",
        "number": 5,
    }

    response = client.post("/bookmarks", json=bookmark)

    assert response.status_code == 422


def test_delete_bookmark_rejects_negative_id(client):
    response = client.delete("/bookmarks/-1")

    assert response.status_code == 422
