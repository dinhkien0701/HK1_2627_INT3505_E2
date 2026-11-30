import os
from datetime import datetime, timedelta, timezone

import jwt

os.environ["JWT_SECRET"] = "test-secret-with-at-least-32-bytes"
os.environ["DATABASE_URL"] = "sqlite:///test.db"
os.environ["RATE_LIMIT_STORAGE_URI"] = "memory://"
os.environ["ITEMS_RATE_LIMIT"] = "2 per minute"

from app_secure import app


def make_token(subject="test-user"):
    return jwt.encode(
        {
            "sub": subject,
            "exp": datetime.now(timezone.utc) + timedelta(minutes=5),
        },
        os.environ["JWT_SECRET"],
        algorithm="HS256",
    )


def post_items(token=None, subject="test-user"):
    headers = {}
    if token is not None:
        headers["Authorization"] = f"Bearer {token}"
    else:
        headers["Authorization"] = f"Bearer {make_token(subject)}"
    return app.test_client().post(
        "/items",
        headers=headers,
        base_url="https://localhost",
    )


def test_items_requires_a_valid_bearer_token():
    client = app.test_client()

    missing = client.post("/items", base_url="https://localhost")
    invalid = client.post(
        "/items",
        headers={"Authorization": "Bearer not-a-jwt"},
        base_url="https://localhost",
    )

    assert missing.status_code == 401
    assert missing.get_json() == {"error": "missing token"}
    assert invalid.status_code == 401
    assert invalid.get_json() == {"error": "invalid token"}


def test_valid_token_returns_fixed_items_json():
    response = post_items(subject="valid-user")

    assert response.status_code == 200
    assert response.get_json() == {"items": [{"id": 1, "name": "demo"}]}


def test_items_are_rate_limited_per_authenticated_user():
    token = make_token("limited-user")

    responses = [post_items(token=token) for _ in range(3)]

    assert [response.status_code for response in responses] == [200, 200, 429]
    assert responses[-1].get_json() == {"error": "rate limit exceeded"}


def test_security_headers_are_present():
    response = app.test_client().get("/healthz", base_url="https://localhost")

    assert response.status_code == 200
    assert response.headers["Strict-Transport-Security"]
    assert response.headers["Content-Security-Policy"] == "default-src 'none'"
    assert response.headers["X-Content-Type-Options"] == "nosniff"


def test_http_requests_are_redirected_to_https():
    response = app.test_client().get("/healthz", base_url="http://localhost")

    assert response.status_code == 302
    assert response.headers["Location"] == "https://localhost/healthz"
