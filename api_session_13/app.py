import os

from flask import Flask, abort, jsonify, request
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from analytics import Base, install_analytics

VERSION = "2026-08-31"
TIERS = {
    "free": (10_000, 0.50),
    "pro": (1_000_000, 0.30),
    "ent": (None, 0.10),
}
CALL_COUNTS = {}

app = Flask(__name__)

database_url = os.environ.get("DATABASE_URL", "sqlite://")
engine_options = {}
if database_url in {"sqlite://", "sqlite:///:memory:"}:
    engine_options = {
        "connect_args": {"check_same_thread": False},
        "poolclass": StaticPool,
    }

engine = create_engine(database_url, **engine_options)
Base.metadata.create_all(engine)
db = sessionmaker(bind=engine, expire_on_commit=False)
install_analytics(app, db)


def _call_count(cid):
    return CALL_COUNTS.get(cid, 0)


@app.get("/api/v1/pricing")
def get_pricing():
    response = jsonify({"v": VERSION, "tiers": TIERS})
    response.headers["X-Pricing-Version"] = VERSION
    response.headers["Cache-Control"] = "public, max-age=60"
    return response


@app.get("/api/v1/usage/<cid>")
def get_usage(cid):
    tier = request.args.get("tier", "free")
    if tier not in TIERS:
        abort(400)

    quota, rate = TIERS[tier]
    calls = _call_count(cid)
    billable = 0 if quota is None else max(0, calls - quota)
    response = jsonify(
        {
            "cid": cid,
            "calls": calls,
            "cost_usd": round(billable / 1000 * rate, 4),
            "v": VERSION,
        }
    )
    response.headers["Cache-Control"] = "no-store"
    return response
