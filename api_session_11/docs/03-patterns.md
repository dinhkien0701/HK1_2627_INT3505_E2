# Phần 3: Các pattern API

Các pattern dưới đây được nhận diện từ cách tài liệu OpenWeatherMap mô tả hai endpoint đã chọn. Đây là phân tích các quy ước thiết kế quan sát được; riêng việc dùng endpoint dạng REST-like không đủ để kết luận API tuân thủ đầy đủ REST.

## 1. Endpoint hướng tài nguyên và truy vấn chỉ đọc

Các đường dẫn `/data/2.5/weather` và `/data/2.5/forecast` biểu thị hai tài nguyên/chức năng rõ ràng. Tài liệu minh họa việc truy vấn chúng bằng URL và các tham số, không nêu request body. Vì vậy có thể mô tả đây là cách thiết kế REST-like, hướng tài nguyên và phù hợp với thao tác đọc.

Tài liệu không ghi rõ HTTP method trong ví dụ; `GET` ở đây được suy ra từ dạng URL truy vấn, không phải trích dẫn method được nêu trực tiếp.

**Lợi ích:** endpoint dễ hiểu theo chức năng, và các truy vấn đọc có thể được biểu diễn gọn bằng URL.

## 2. Query parameters cho vị trí và tùy chọn truy vấn

Hai endpoint nhận `lat` và `lon` để chỉ vị trí. Các tham số như `units` và `lang` điều chỉnh cách biểu diễn kết quả; endpoint dự báo còn có `cnt` để giới hạn số mốc thời gian. Đây là pattern dùng query parameters để truyền tiêu chí truy vấn và tùy chọn mà không cần tạo endpoint riêng cho từng biến thể.

**Lợi ích:** người gọi có thể thay đổi vị trí, đơn vị đo hoặc ngôn ngữ bằng các tham số độc lập.

## 3. JSON mặc định, hỗ trợ thêm định dạng phản hồi

JSON là định dạng mặc định ở cả hai endpoint. Tài liệu thời tiết hiện tại còn cho phép chọn XML hoặc HTML qua `mode`; tài liệu dự báo cho phép chọn XML. Đây là pattern cung cấp một định dạng mặc định phổ biến, đồng thời hỗ trợ định dạng khác cho một số nhu cầu tích hợp.

**Lợi ích:** phần lớn client có thể dùng JSON mặc định, trong khi client cần XML (hoặc HTML ở endpoint thời tiết hiện tại) có lựa chọn khác.

## 4. Response có cấu trúc và trường mã hóa cho máy

Response thời tiết hiện tại nhóm dữ liệu trong các object như `main`, `wind`, `clouds`, đồng thời trả `weather` dưới dạng mảng. Mỗi phần tử thời tiết có `id` và văn bản như `main`/`description`; tham số `lang` cho phép yêu cầu văn bản theo ngôn ngữ. Response dự báo dùng `list` chứa các mốc thời gian, giúp phân biệt dữ liệu theo từng thời điểm.

**Lợi ích:** client có thể đọc các trường có cấu trúc và mã điều kiện thời tiết để xử lý, đồng thời dùng phần mô tả để hiển thị cho người dùng.

## 5. API key làm cơ chế xác thực

Các ví dụ gọi API yêu cầu tham số `appid` chứa API key. Đây là cơ chế xác thực bằng API key thường gặp ở API công khai. Tuy nhiên, tài liệu đặt key trong query string; cách truyền cụ thể này sẽ được đánh giá riêng ở phần phản mẫu, không xem là khuyến nghị bảo mật.

## Nguồn tham khảo

| Nguồn | Bằng chứng được sử dụng |
| --- | --- |
| [Current weather data](https://openweathermap.org/api/current.md) | Endpoint và query parameters; định dạng JSON/XML/HTML; cấu trúc response với `main`, `weather`, `wind` và trường ngôn ngữ. |
| [5 day weather forecast](https://openweathermap.org/api/forecast5) | Endpoint dự báo, tham số `cnt`/`mode`, định dạng JSON/XML và cấu trúc response dùng `list`. |
