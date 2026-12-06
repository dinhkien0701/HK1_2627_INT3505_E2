# Phần 5: Kết luận


- [Phần 1](./01-pham-vi.md) giới hạn bài phân tích vào API thời tiết hiện tại và dự báo 5 ngày / mỗi 3 giờ.
- [Phần 2](./02-tong-quan-api.md) ghi lại hai endpoint, tham số chính và dạng response dựa trên tài liệu OpenWeatherMap.
- [Phần 3](./03-patterns.md) nêu các quy ước thiết kế quan sát được. Tài liệu không ghi rõ HTTP method trong ví dụ, vì vậy `GET` được đánh dấu là suy luận; bài phân tích cũng không khẳng định API tuân thủ đầy đủ REST.
- [Phần 4](./04-antipattern.md) nêu việc truyền API key trong query string, có bằng chứng từ tài liệu OpenWeatherMap và đánh giá rủi ro dựa trên hướng dẫn OWASP.

## Kết luận

Hai endpoint khảo sát có các pattern thực dụng như endpoint hướng tài nguyên, query parameters cho vị trí và tùy chọn, cùng response JSON có cấu trúc. Đây là những pattern được quan sát trong tài liệu, không phải kết luận rằng toàn bộ API tuân thủ mọi ràng buộc của REST.

Phản mẫu nổi bật là đặt API key trong URL qua `appid`. Cách này có thể làm lộ key qua log và các hệ thống ghi nhận URL. Khi sử dụng API, nên giữ key ở backend, che key khỏi log và xoay vòng nếu bị lộ.

## Giới hạn

Phân tích chỉ bao quát hai endpoint API v2.5 nêu trong phạm vi. Các nhận định dựa trên tài liệu công khai, không bao gồm kiểm thử trực tiếp bằng API key hoặc xác minh các hành vi không được tài liệu hóa.

## Nguồn xác minh

- [OpenWeatherMap: Current weather data](https://openweathermap.org/api/current.md)
- [OpenWeatherMap: 5 day weather forecast](https://openweathermap.org/api/forecast5)
- [OWASP WSTG: Testing API Authentication Mechanisms](https://wstg.owasp.org/latest/16-API_Testing/05-Testing_API_Authentication_Mechanisms/)
