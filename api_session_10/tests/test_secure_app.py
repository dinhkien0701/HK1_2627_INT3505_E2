import os
from datetime import datetime, timedelta, timezone

import jwt
import pytest

os.environ["JWT_SECRET"] = "test-secret-with-at-least-32-bytes"
os.environ["DATABASE_URL"] = "sqlite:///test.db"
os.environ["RATE_LIMIT_STORAGE_URI"] = "memory://"
os.environ["ITEMS_RATE_LIMIT"] = "4 per minute"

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


def post_items(token=None, subject="test-user", payload=None):
    headers = {}
    if token is not None:
        headers["Authorization"] = f"Bearer {token}"
    else:
        headers["Authorization"] = f"Bearer {make_token(subject)}"
    return app.test_client().post(
        "/items",
        json=payload if payload is not None else {"name": "book"},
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
    expired_token = jwt.encode(
        {
            "sub": "expired-user",
            "exp": datetime.now(timezone.utc) - timedelta(minutes=1),
        },
        os.environ["JWT_SECRET"],
        algorithm="HS256",
    )
    expired = client.post(
        "/items",
        headers={"Authorization": f"Bearer {expired_token}"},
        base_url="https://localhost",
    )

    assert missing.status_code == 401
    assert missing.get_json() == {"error": "missing token"}
    assert invalid.status_code == 401
    assert invalid.get_json() == {"error": "invalid token"}
    assert expired.status_code == 401
    assert expired.get_json() == {"error": "invalid token"}


def test_valid_token_and_name_returns_created_item():
    response = post_items(subject="valid-user", payload={"name": "book"})

    assert response.status_code == 201
    assert response.get_json() == {"id": 42, "name": "book"}


def test_name_at_maximum_length_is_accepted():
    name = "x" * 64
    response = post_items(subject="maximum-name-user", payload={"name": name})

    assert response.status_code == 201
    assert response.get_json() == {"id": 42, "name": name}


@pytest.mark.parametrize(
    "payload",
    [
        [],
        {},
        {"name": ""},
        {"name": "x" * 65},
        {"name": 42},
        {"name": None},
    ],
)
def test_invalid_item_names_return_400(payload):
    response = post_items(
        subject=f"invalid-name-{payload!r}",
        payload=payload,
    )

    assert response.status_code == 400
    assert response.get_json() == {"error": "invalid name"}


def test_malformed_json_returns_400():
    response = app.test_client().post(
        "/items",
        data="{",
        content_type="application/json",
        headers={"Authorization": f"Bearer {make_token('malformed-json-user')}"},
        base_url="https://localhost",
    )

    assert response.status_code == 400
    assert response.get_json() == {"error": "invalid name"}


def test_items_are_rate_limited_per_authenticated_user():
    token = make_token("limited-user")

    responses = [post_items(token=token, payload={"name": "book"}) for _ in range(5)]

    assert [response.status_code for response in responses] == [
        201,
        201,
        201,
        201,
        429,
    ]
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
