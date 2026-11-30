import os
from functools import wraps

import jwt
from flask import Flask, g, jsonify, request
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from flask_talisman import Talisman


JWT_SECRET = os.environ.get("JWT_SECRET", "")
DATABASE_URL = os.environ.get("DATABASE_URL", "")
RATE_LIMIT_STORAGE_URI = os.environ.get(
    "RATE_LIMIT_STORAGE_URI", "redis://localhost:6379/0"
)

if len(JWT_SECRET.encode("utf-8")) < 32:
    raise RuntimeError("JWT_SECRET must be set to at least 32 bytes.")
if not DATABASE_URL:
    raise RuntimeError("DATABASE_URL must be set.")

app = Flask(__name__)
app.config.update(
    DEBUG=False,
    JWT_SECRET_KEY=JWT_SECRET,
    DATABASE_URL=DATABASE_URL,
)

Talisman(
    app,
    force_https=True,
    strict_transport_security=True,
    content_security_policy={"default-src": "'none'"},
)


def decode_token(token):
    return jwt.decode(
        token,
        JWT_SECRET,
        algorithms=["HS256"],
        options={"require": ["sub", "exp"]},
    )


def client_key():
    authorization = request.headers.get("Authorization", "")
    if authorization.startswith("Bearer "):
        try:
            subject = decode_token(authorization[7:])["sub"]
        except jwt.InvalidTokenError:
            pass
        else:
            return f"user:{subject}"
    return f"ip:{get_remote_address()}"


limiter = Limiter(
    key_func=client_key,
    app=app,
    default_limits=[],
    storage_uri=RATE_LIMIT_STORAGE_URI,
)


def jwt_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        authorization = request.headers.get("Authorization", "")
        if not authorization.startswith("Bearer "):
            return jsonify(error="missing token"), 401

        try:
            claims = decode_token(authorization[7:])
        except jwt.InvalidTokenError:
            return jsonify(error="invalid token"), 401

        g.current_user = claims["sub"]
        return view(*args, **kwargs)

    return wrapped


@app.get("/healthz")
def healthz():
    return jsonify(status="ok"), 200


@app.errorhandler(429)
def rate_limit_exceeded(_error):
    return jsonify(error="rate limit exceeded"), 429


@app.post("/items")
@limiter.limit(os.environ.get("ITEMS_RATE_LIMIT", "10 per minute"))
@jwt_required
def create_item():
    body = request.get_json(silent=True)
    name = body.get("name") if isinstance(body, dict) else None
    if not isinstance(name, str) or not 1 <= len(name) <= 64:
        return jsonify(error="invalid name"), 400

    return jsonify(id=42, name=name), 201
