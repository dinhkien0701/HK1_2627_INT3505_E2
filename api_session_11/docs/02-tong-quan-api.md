# Phần 2: Tổng quan API OpenWeatherMap

## Phạm vi khảo sát

Phần này khảo sát hai endpoint thuộc API v2.5: thời tiết hiện tại và dự báo 5 ngày với dữ liệu theo bước 3 giờ. Tài liệu hướng dẫn truyền tọa độ địa lý và API key qua các tham số truy vấn trên HTTPS.

| Chức năng | Endpoint | Dữ liệu chính |
| --- | --- | --- |
| Thời tiết hiện tại | `GET https://api.openweathermap.org/data/2.5/weather` | Điều kiện thời tiết tại thời điểm truy vấn; phản hồi JSON có các trường như `coord`, `weather`, `main`, `wind`, `clouds` và `dt`. |
| Dự báo 5 ngày / mỗi 3 giờ | `GET https://api.openweathermap.org/data/2.5/forecast` | Danh sách các mốc dự báo trong trường `list`, cùng thông tin vị trí trong `city`; mỗi mốc có thời gian và các dữ liệu thời tiết. |

## Quy ước request

- Cả hai endpoint đều yêu cầu `lat`, `lon` và `appid` (API key).
- `units` là tùy chọn: `standard` (mặc định), `metric` hoặc `imperial`.
- Có thể dùng `lang` để chọn ngôn ngữ văn bản trong phản hồi.
- Endpoint thời tiết hiện tại mặc định trả JSON; tài liệu còn nêu `mode=xml` và `mode=html`. Endpoint dự báo mặc định trả JSON và hỗ trợ `mode=xml`.
- Endpoint dự báo hỗ trợ `cnt` để giới hạn số mốc thời gian trong phản hồi.
- Tài liệu khuyến nghị dùng Geocoding API để đổi tên địa điểm hoặc mã bưu chính sang tọa độ; chức năng geocoder tích hợp được ghi là đã ngừng phát triển và bảo trì.
- Tài liệu trình bày request dưới dạng URL với query parameters; ký hiệu `GET` trong bảng thể hiện kiểu gọi suy ra từ dạng request này.

## Quy ước response

- Response có cấu trúc JSON mặc định; một số endpoint hỗ trợ XML, và endpoint thời tiết hiện tại cũng nêu HTML.
- Thời gian được biểu diễn bằng Unix timestamp UTC ở các trường như `dt`; dự báo cũng có `dt_txt`.
- Đơn vị nhiệt độ mặc định là Kelvin; lựa chọn `metric` dùng Celsius và `imperial` dùng Fahrenheit.
- Một số trường có thể không xuất hiện nếu hiện tượng thời tiết tương ứng không được đo hoặc tính toán tại thời điểm và vị trí đó.

## Nguồn tham khảo

| Nguồn | Nội dung sử dụng |
| --- | --- |
| [Current weather data](https://openweathermap.org/api/current.md) | Endpoint thời tiết hiện tại, tham số, định dạng và cấu trúc response. |
| [5 day weather forecast](https://openweathermap.org/api/forecast5) | Endpoint dự báo, bước thời gian, tham số và cấu trúc response. |
| [Geocoding API](https://openweathermap.org/api/geocoding-api.md) | Tham khảo cách chuyển tên địa điểm và mã bưu chính thành tọa độ. |
