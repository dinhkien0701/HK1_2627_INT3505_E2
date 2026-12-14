import app as pricing_app


def test_pricing_returns_three_tiers():
    response = pricing_app.app.test_client().get("/api/v1/pricing")

    assert response.status_code == 200
    assert response.get_json()["tiers"] == {
        "free": [10_000, 0.5],
        "pro": [1_000_000, 0.3],
        "ent": [None, 0.1],
    }


def test_pricing_version_and_cache_headers():
    response = pricing_app.app.test_client().get("/api/v1/pricing")

    assert response.headers["X-Pricing-Version"] == "2026-08-31"
    assert response.headers["Cache-Control"] == "public, max-age=60"


def test_free_tier_has_zero_cost_and_usage_is_not_cached(monkeypatch):
    monkeypatch.setattr(pricing_app, "_call_count", lambda cid: 10_000)

    response = pricing_app.app.test_client().get(
        "/api/v1/usage/customer-1?tier=free"
    )

    assert response.status_code == 200
    assert response.get_json()["cost_usd"] == 0.0
    assert response.headers["Cache-Control"] == "no-store"


def test_usage_cost_is_calculated_above_quota(monkeypatch):
    monkeypatch.setattr(pricing_app, "_call_count", lambda cid: 12_050)

    response = pricing_app.app.test_client().get(
        "/api/v1/usage/customer-1?tier=free"
    )

    assert response.get_json() == {
        "cid": "customer-1",
        "calls": 12_050,
        "cost_usd": 1.025,
        "v": "2026-08-31",
    }


def test_unknown_tier_returns_bad_request():
    response = pricing_app.app.test_client().get(
        "/api/v1/usage/customer-1?tier=unknown"
    )

    assert response.status_code == 400
