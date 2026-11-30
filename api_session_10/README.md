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

Workflow tại [`.github/workflows/api-session-10.yml`](../.github/workflows/api-session-10.yml) chạy test khi push lên `main` hoặc chạy thủ công. Sau khi test đạt, workflow build và publish image lên GHCR, rồi SSH vào VM để deploy. Image đưa vào deploy được ghim bằng digest SHA-256, không dùng tag `latest`.

Tạo GitHub Environment tên `production` và thêm các secret:

- `PROD_HOST`: địa chỉ VM.
- `PROD_USER`: user SSH có quyền chạy Docker.
- `SSH_PRIVATE_KEY`: private key dùng cho kết nối SSH.

Trên Ubuntu VM, cài Docker, cấp cho user deploy quyền Docker, và đăng nhập GHCR bằng credential có quyền đọc package (`read:packages`) để `docker pull` hoạt động:

```bash
echo "$GHCR_READ_TOKEN" | docker login ghcr.io --username <github-user> --password-stdin
```

Chép `deploy.sh` lên `/opt/api/deploy.sh`, cấp quyền thực thi, rồi mở cổng TCP 8000 trên firewall.

```bash
sudo mkdir -p /opt/api
sudo install -m 0755 deploy.sh /opt/api/deploy.sh
```

Script chỉ nhận image GHCR ghim bằng digest. Script tải image trước khi thay container, kiểm tra `/healthz` trong khoảng 60 giây; nếu container mới không khởi động hoặc không healthy, nó khôi phục container trước đó. Cổng host mặc định là 8000; có thể đổi bằng biến môi trường `PORT` trên VM.
