# Flask API CI/CD trên Ubuntu VM

Ứng dụng cung cấp `GET /healthz` (HTTP 200) và chạy bằng Gunicorn trên cổng 8000.

## Chạy và kiểm thử local

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt pytest
pytest -q
gunicorn --bind 0.0.0.0:8000 app:app
```

```bash
docker build -t flask-api:local .
docker run --rm -p 8000:8000 flask-api:local
```

## CI/CD

Workflow tại [`.github/workflows/api-session-10.yml`](../.github/workflows/api-session-10.yml) chạy test, build và publish image GHCR khi push lên `main` hoặc chạy thủ công. Job `deploy` chỉ in thông báo giả lập rồi kết thúc; nó không SSH, không dùng self-hosted runner và không truy cập máy Ubuntu. Không cần secrets deploy.

Image được publish với tag theo commit và deploy reference minh họa được ghim bằng digest SHA-256. `deploy.sh` là phần triển khai mẫu, không được workflow gọi.
