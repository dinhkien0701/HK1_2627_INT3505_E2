# API định giá và SDK Python

Project này gồm Flask API ở `app.py` và SDK Python có thể cài bằng `pip` trong
thư mục `uetshop_sdk/`. SDK yêu cầu Python 3.9 trở lên.

## Cài đặt

Chạy tại thư mục `api_session_13`:

```bash
python -m pip install -e .
```

Lệnh này cài SDK cùng thư viện `requests`. Để cài các dependency phục vụ API và
kiểm thử:

```bash
python -m pip install -r requirements.txt
```

## Chạy API

Mở terminal thứ nhất tại thư mục `api_session_13`:

```bash
export FLASK_APP=app.py
flask run --port 5000
```

## Gọi API bằng SDK

Trong terminal thứ hai, tại thư mục `api_session_13`:

```python
from uetshop_sdk import UetShopClient

client = UetShopClient(api_key="sk_test_demo")
print(client.pricing())
print(client.usage("customer-1", tier="free"))
```

SDK chấp nhận API key bắt đầu bằng `sk_test_` hoặc `sk_live_`, gửi key qua
header `Authorization: Bearer ...`, và mặc định gọi `http://localhost:5000`.
Có thể đổi địa chỉ bằng `base`, số lần thử tối đa bằng `retries` và timeout
bằng `timeout`.

## Retry và lỗi

SDK thử lại tối đa `retries` lần khi nhận HTTP 429 hoặc 5xx, với thời gian chờ
tăng theo cấp số nhân (tối đa 8 giây). Các lỗi 4xx không được thử lại và được
ném dưới dạng `APIError`; có thể đọc `code` và `status` từ exception. API ở
bài 1 là bản minh họa, chưa xác thực API key ở phía server.

## Kiểm thử

```bash
python -m pytest -q tests/
```
