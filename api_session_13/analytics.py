import time
from datetime import datetime, timedelta, timezone

from flask import Flask, g, jsonify, request
from sqlalchemy import DateTime, Float, Integer, String, func, select
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker


class Base(DeclarativeBase):
    pass


def _utc_now():
    return datetime.now(timezone.utc).replace(tzinfo=None)


def _safe_customer_id():
    customer_id = request.headers.get("X-Customer-Id", "anon").strip()
    if (
        not customer_id
        or "@" in customer_id
        or customer_id.lower().startswith("bearer ")
        or customer_id.lower().startswith(("sk_live_", "sk_test_"))
    ):
        return "anon"
    return customer_id[:64]


class ApiEvent(Base):
    __tablename__ = "api_events"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    customer_id: Mapped[str] = mapped_column(String(64), index=True)
    endpoint: Mapped[str] = mapped_column(String(128), index=True)
    status: Mapped[int] = mapped_column(Integer, index=True)
    latency_ms: Mapped[float] = mapped_column(Float)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(), default=_utc_now, index=True
    )


def install_analytics(app: Flask, db: sessionmaker) -> None:
    @app.before_request
    def _start_timer():
        g.analytics_started_at = time.perf_counter()

    @app.after_request
    def _log_response(response):
        if request.endpoint == "admin_metrics" or request.path.startswith(
            ("/admin", "/health")
        ):
            return response

        event = ApiEvent(
            customer_id=_safe_customer_id(),
            endpoint=(request.endpoint or "?")[:128],
            status=response.status_code,
            latency_ms=(time.perf_counter() - g.analytics_started_at) * 1000,
        )
        with db.begin() as session:
            session.add(event)
        return response

    @app.get("/api/v1/admin/metrics")
    def admin_metrics():
        now = _utc_now()
        today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
        month_start = now - timedelta(days=30)

        with db() as session:
            today_calls = session.scalar(
                select(func.count(ApiEvent.id)).where(
                    ApiEvent.created_at >= today_start
                )
            )
            active_customers = session.scalar(
                select(func.count(func.distinct(ApiEvent.customer_id))).where(
                    ApiEvent.created_at >= month_start,
                    ApiEvent.customer_id != "anon",
                )
            )

        return jsonify(
            today_calls=today_calls,
            api_mau_30d=active_customers,
        )
