# Phần 4: Phản mẫu

## API key được truyền trong query string

### Bằng chứng

Tài liệu OpenWeatherMap yêu cầu tham số `appid` và minh họa request thời tiết hiện tại theo dạng:

```text
https://api.openweathermap.org/data/2.5/weather?lat={lat}&lon={lon}&appid={API key}
```

Như vậy API key là một phần của URL query string, không chỉ là thông tin được gửi trong phần thân request.

### Vì sao đây là phản mẫu

URL thường được ghi lại trong access log của máy chủ, reverse proxy, CDN và công cụ giám sát; URL cũng có thể xuất hiện trong lịch sử trình duyệt. OWASP cảnh báo API key đặt trong query string có thể bị lộ qua các bản ghi này. HTTPS mã hóa dữ liệu trên đường truyền nhưng không ngăn các thành phần đầu cuối ghi lại URL.

### Tác động

Người có được key có thể sử dụng key để gọi API dưới danh nghĩa chủ sở hữu. Tùy giới hạn và quyền của key, việc này có thể làm cạn hạn mức, gây gián đoạn dịch vụ hoặc khiến chủ key phải xử lý việc thu hồi và cấp lại key. Mức độ ảnh hưởng phụ thuộc vào phạm vi và giới hạn được cấu hình cho key.

### Biện pháp giảm thiểu

- Không nhúng API key dùng chung vào mã nguồn frontend, ứng dụng công khai hoặc URL có thể chia sẻ.
- Với ứng dụng của mình, đặt key ở backend và để backend gọi OpenWeatherMap; không gửi key xuống client.
- Che hoặc loại bỏ giá trị `appid` khỏi access log, log của proxy/CDN, hệ thống giám sát và thông báo lỗi.
- Nếu key đã bị lộ, thu hồi hoặc xoay vòng key; dùng giới hạn và quyền tối thiểu nếu nhà cung cấp hỗ trợ.
- Khi thiết kế API của riêng mình, ưu tiên truyền credential qua header xác thực thay vì query string. Đây là khuyến nghị thiết kế chung; không khẳng định OpenWeatherMap hỗ trợ header thay cho `appid`.

## Nguồn tham khảo

| Nguồn | Bằng chứng được sử dụng |
| --- | --- |
| [OpenWeatherMap: Current weather data](https://openweathermap.org/api/current.md) | `appid` là tham số bắt buộc và ví dụ request đặt API key trong query string. |
| [OWASP WSTG: Testing API Authentication Mechanisms](https://wstg.owasp.org/latest/16-API_Testing/05-Testing_API_Authentication_Mechanisms/) | API key trong query string có thể bị lộ qua server/proxy/CDN logs và browser history; khuyến nghị truyền key qua header. |
