# API định giá, SDK Python và analytics

Project gồm Flask API định giá/usage, SDK Python trong `uetshop_sdk/` và
middleware ghi nhận request vào SQLAlchemy. SDK yêu cầu Python 3.9 trở lên.

## Cài đặt

Tại thư mục `api_session_13`, cài các dependency của API và kiểm thử:

```bash
python -m pip install -r requirements.txt
python -m pip install -e .
```

## Chạy API

Mở terminal tại thư mục `api_session_13`:

```bash
export FLASK_APP=app.py
flask run --port 5000
```

Mặc định analytics dùng SQLite trong bộ nhớ. Để lưu sự kiện vào SQLite file
hoặc cơ sở dữ liệu SQLAlchemy khác, đặt `DATABASE_URL` trước khi chạy, ví dụ:

```bash
export DATABASE_URL=sqlite:///api_events.db
```

## Gọi bằng SDK

```python
from uetshop_sdk import UetShopClient

client = UetShopClient(api_key="sk_test_demo")
print(client.pricing())
print(client.usage("customer-1", tier="free"))
```

SDK gửi API key qua header `Authorization: Bearer ...`. API minh họa hiện chưa
xác thực key ở phía server.

## Analytics

Middleware đo thời gian xử lý bằng `time.perf_counter()` và lưu endpoint,
customer ID, HTTP status, độ trễ (mili giây) cùng thời điểm UTC vào bảng
`api_events`. Nếu không có `X-Customer-Id`, sự kiện được gán cho `anon`.
Middleware không lưu URL đầy đủ, nội dung request hay header Authorization.
Email, Bearer token và key có tiền tố `sk_live_`/`sk_test_` trong
`X-Customer-Id` được thay bằng `anon`. Metrics và health-check không được ghi
thành event.

`GET /api/v1/admin/metrics` trả về:

```json
{
  "today_calls": 123,
  "api_mau_30d": 12
}
```

`today_calls` là tổng request được ghi nhận từ đầu ngày UTC; `api_mau_30d` là
số customer ID riêng biệt có hoạt động trong 30 ngày gần nhất, không tính
`anon`.

## Lưu ý khi đưa lên production

- Đưa thao tác ghi event sang hàng đợi như Celery/RQ để không chặn request.
- Cân nhắc sampling khi lưu lượng cao; giữ đủ dữ liệu để metrics có ý nghĩa.
- Chỉ gửi customer ID dạng opaque, không gửi email/PII; không ghi API key,
  token hay dữ liệu nhạy cảm vào event.
- Dùng idempotency key cho thao tác tính phí để client retry không tính tiền
trùng.
- Bảo vệ endpoint metrics bằng xác thực và phân quyền.
- Có thể xuất event định kỳ sang data warehouse để phân tích; nếu dùng DB khác
SQLite, cài thêm driver SQLAlchemy phù hợp.

## Kiểm thử

```bash
python -m pytest -q tests/
```
