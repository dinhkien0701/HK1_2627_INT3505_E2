from datetime import timedelta

import pytest
from flask import Flask, jsonify
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker

from analytics import ApiEvent, Base, _utc_now, install_analytics


@pytest.fixture
def analytics_client(tmp_path):
    engine = create_engine(f"sqlite:///{tmp_path / 'events.sqlite'}")
    Base.metadata.create_all(engine)
    db = sessionmaker(bind=engine, expire_on_commit=False)

    app = Flask(__name__)

    @app.get("/sample")
    def sample():
        return jsonify(status="ok")

    @app.get("/healthz")
    def healthz():
        return jsonify(status="ok")

    install_analytics(app, db)
    return app.test_client(), db


def test_middleware_stores_endpoint_status_customer_and_latency(analytics_client):
    client, db = analytics_client
    response = client.get("/sample", headers={"X-Customer-Id": "customer-1"})

    assert response.status_code == 200
    with db() as session:
        event = session.scalar(select(ApiEvent))

    assert event.customer_id == "customer-1"
    assert event.endpoint == "sample"
    assert event.status == 200
    assert event.latency_ms >= 0


def test_metrics_counts_today_calls_and_distinct_active_customers(analytics_client):
    client, _ = analytics_client
    client.get("/sample", headers={"X-Customer-Id": "customer-1"})
    client.get("/sample", headers={"X-Customer-Id": "customer-1"})
    client.get("/sample", headers={"X-Customer-Id": "customer-2"})
    client.get("/healthz")

    response = client.get("/api/v1/admin/metrics")

    assert response.get_json() == {"today_calls": 3, "api_mau_30d": 2}


def test_metrics_excludes_events_older_than_30_days(analytics_client):
    client, db = analytics_client
    with db.begin() as session:
        session.add_all(
            [
                ApiEvent(
                    customer_id="recent-customer",
                    endpoint="sample",
                    status=200,
                    latency_ms=1,
                    created_at=_utc_now() - timedelta(days=29),
                ),
                ApiEvent(
                    customer_id="old-customer",
                    endpoint="sample",
                    status=200,
                    latency_ms=1,
                    created_at=_utc_now() - timedelta(days=31),
                ),
            ]
        )

    response = client.get("/api/v1/admin/metrics")

    assert response.get_json() == {"today_calls": 0, "api_mau_30d": 1}


def test_metrics_and_health_requests_are_not_logged(analytics_client):
    client, db = analytics_client
    client.get("/healthz")
    client.get("/api/v1/admin/metrics")

    with db() as session:
        events = session.scalars(select(ApiEvent)).all()

    assert events == []


def test_email_and_secret_like_customer_ids_are_redacted(analytics_client):
    client, db = analytics_client
    client.get("/sample", headers={"X-Customer-Id": "user@example.com"})
    client.get("/sample", headers={"X-Customer-Id": "sk_live_example"})
    client.get("/sample", headers={"X-Customer-Id": "Bearer token-value"})

    with db() as session:
        customer_ids = session.scalars(
            select(ApiEvent.customer_id).order_by(ApiEvent.id)
        ).all()

    assert customer_ids == ["anon", "anon", "anon"]
