**Task 11: Addon Social CRM Deal** là bài tập xây dựng một Odoo Addon tích hợp REST API để tiếp nhận thông tin khách hàng và bài đăng từ Facebook/TikTok rồi lưu trực tiếp thành CRM Deal (`crm.lead`) trong Odoo.

### 1. Tóm tắt thông tin tổng quan

| Hạng mục                           | Chi tiết                                                             |
| ---------------------------------- | -------------------------------------------------------------------- |
| **Tên bài tập**                    | Addon Social CRM Deal (Nhóm: Social CRM)                             |
| **Mục tiêu**                       | Lưu thông tin khách hàng từ Facebook/TikTok vào Odoo CRM             |
| **Công nghệ chính**                | Odoo Addon, REST API                                                 |
| **Luồng dữ liệu**                  | Facebook/TikTok App $\rightarrow$ Odoo `crm.lead`                    |
| **Độ khó / Đối tượng**             | Trung bình (TTS Odoo/API)                                            |
| **Deliverables**                   | Addon, API docs, Demo                                                |
| **Trạng thái (theo file tiến độ)** | Đã giao cho Minh Duy (Ngày giao & Deadline: 26/08/2026, Tiến độ: 0%) |

---

### 2. Giải thích chi tiết các phần cần làm

#### A. Mở rộng Model & Giao diện (Odoo Addon)

Để Odoo có chỗ chứa dữ liệu mạng xã hội, addon cần kế thừa (`_inherit`) model `crm.lead` và bổ sung 6 custom fields:

- `x_social_platform`: Nền tảng mạng xã hội (Facebook, TikTok...).
- `x_social_profile_name`: Tên tài khoản/profile của khách hàng.
- `x_social_profile_url`: Đường dẫn đến trang cá nhân khách hàng.
- `x_social_post_url`: Đường dẫn đến bài đăng liên quan.
- `x_social_page_url`: Đường dẫn đến Fanpage/kênh (nếu có).
- `x_social_post_text`: Nội dung bài đăng hoặc bình luận của khách hàng.

Sau khi thêm field vào model, cần kế thừa view của `crm.lead` (ít nhất là **Form view**, ví dụ thêm một tab hoặc group "Social Info") để nhân viên kinh doanh có thể xem và chỉnh sửa trực tiếp các thông tin này trên giao diện Odoo.

#### B. Xây dựng REST API (`POST /social_deal/create`)

Viết một Odoo HTTP Controller mở endpoint `POST /social_deal/create` để ứng dụng bên ngoài (như tool/extension lấy dữ liệu từ Facebook/TikTok) gửi dữ liệu vào:

1. **Nhận & kiểm tra dữ liệu (Payload):** Đọc JSON gửi lên gồm thông tin tạo Deal (như tên deal, thông tin liên hệ cơ bản) và 6 trường social ở trên; validate các trường bắt buộc và định dạng dữ liệu.
2. **Tạo bản ghi CRM Deal:** Dùng ORM của Odoo (`request.env['crm.lead'].sudo().create(...)`) để lưu đầy đủ thông tin vào database.
3. **Trả về Response chuẩn:** Trả về JSON kèm HTTP status code phù hợp (ví dụ `200`/`201` kèm `lead_id` vừa tạo khi thành công, hoặc `400`/`500` kèm thông báo lỗi rõ ràng khi thất bại).

#### C. Yêu cầu nâng cao (Bảo mật & Tích hợp trình duyệt)

- **Xác thực bằng API Key:** Kiểm tra API key gửi kèm trong header (ví dụ `X-API-Key` hoặc `Authorization`) đối chiếu với key cấu hình trong hệ thống (`ir.config_parameter` hoặc biến môi trường). Nếu thiếu hoặc sai key thì trả về `401 Unauthorized` để tránh bị gọi API trái phép tạo rác dữ liệu.
- **Cấu hình CORS hợp lý:** Nếu nguồn gọi là web app hoặc browser extension chạy trực tiếp trên nền tảng Facebook/TikTok, trình duyệt sẽ chặn request khác domain. Cần cấu hình CORS header (ví dụ `Access-Control-Allow-Origin` cho đúng domain được phép thay vì mở `*` tùy tiện, cùng các header và method `POST`, `OPTIONS`) để request hoạt động mượt mà và an toàn.

---

### 3. Sản phẩm cần bàn giao (Deliverables)

1. **Odoo Addon:** Source code đầy đủ cấu trúc module (manifest, models, views, controllers, security nếu cần).
2. **API Docs:** Tài liệu mô tả rõ endpoint, headers (API key), JSON request mẫu, JSON response thành công/lỗi (có thể kèm Postman collection hoặc ví dụ `curl`).
3. **Demo:** Chạy thực tế luồng gửi request vào `POST /social_deal/create` và mở giao diện Odoo CRM để kiểm chứng Deal đã được tạo kèm đầy đủ 6 trường thông tin social.

Sa có muốn mình lập kế hoạch triển khai từng bước (không code) hoặc thiết kế mẫu cấu trúc JSON payload/API spec cho task này không?
