# Flask API CI/CD và hardening trên Ubuntu

`app.py` cung cấp `GET /healthz` (HTTP 200). `app_secure.py` minh họa bốn lớp bảo vệ cho `POST /items`: secrets cấu hình qua environment, HTTPS/security headers bằng Flask-Talisman, rate limit theo JWT subject hoặc IP qua Redis, và JWT bearer authentication.

## Chạy và kiểm thử local

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt pytest
python -m pytest -q
gunicorn --bind 0.0.0.0:8000 app:app
```

## Chạy API đã bảo vệ

Cần đặt secret từ môi trường; không ghi secret thật vào mã nguồn. API yêu cầu `JWT_SECRET` tối thiểu 32 bytes và `DATABASE_URL`. Rate limiter dùng Redis mặc định:

```bash
export JWT_SECRET="$(python -c 'import secrets; print(secrets.token_urlsafe(32))')"
export DATABASE_URL="sqlite:///items.db"
export RATE_LIMIT_STORAGE_URI="redis://localhost:6379/0"
gunicorn --bind 0.0.0.0:8000 app_secure:app
```

Chạy Redis riêng trước khi gọi `POST /items`. Route yêu cầu `Authorization: Bearer <JWT>`; token phải ký HS256 bằng `JWT_SECRET` và có `sub`, `exp`. HTTPS được ép bởi Talisman, nên khi chạy local hãy truy cập qua HTTPS hoặc dùng reverse proxy có TLS.

```bash
docker build -t flask-api:local .
export JWT_SECRET="$(python -c 'import secrets; print(secrets.token_urlsafe(32))')"
export DATABASE_URL="sqlite:///items.db"
docker run --rm -p 8000:8000 \
  -e JWT_SECRET -e DATABASE_URL \
  -e RATE_LIMIT_STORAGE_URI="memory://" \
  flask-api:local
```

## CI/CD

Workflow tại [`.github/workflows/api-session-10.yml`](../.github/workflows/api-session-10.yml) chạy test, build và publish image GHCR khi push lên `main` hoặc chạy thủ công. Image chạy `app_secure.py`. Job `deploy` chỉ in thông báo giả lập rồi kết thúc; nó không SSH, không dùng self-hosted runner và không truy cập máy Ubuntu. Không cần secrets deploy.

Image được publish với tag theo commit và deploy reference minh họa được ghim bằng digest SHA-256. `deploy.sh` là phần triển khai mẫu, không được workflow gọi.
