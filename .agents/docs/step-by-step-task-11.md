# Kế hoạch triển khai Task 11: Addon Social CRM Deal

## 1. Mục tiêu & Phạm vi
Xây dựng một Odoo Addon tích hợp REST API giúp các ứng dụng/extension bên ngoài (lấy dữ liệu từ Facebook/TikTok) gửi thông tin khách hàng và bài đăng về để tự động tạo CRM Deal (`crm.lead`) trong Odoo, đảm bảo bảo mật bằng API Key và hỗ trợ CORS an toàn cho trình duyệt.

* **Hệ thống đích:** Odoo CRM (`crm.lead`)
* **Giao thức tích hợp:** REST API (`POST /social_deal/create`)
* **Sản phẩm bàn giao (Deliverables):** Source code Odoo Addon, tài liệu API (kèm Postman collection / `curl`), kịch bản Demo thực tế.

---

## 2. Lộ trình triển khai theo từng giai đoạn

| Giai đoạn | Nội dung chính | Đầu ra (Output) |
| :--- | :--- | :--- |
| **Giai đoạn 1: Thiết kế & Khởi tạo** | Chốt cấu trúc module, schema 6 custom fields, API contract (request/response) và cơ chế lưu API Key / CORS origins. | Cấu trúc thư mục addon, file `__manifest__.py`, tài liệu đặc tả API nháp. |
| **Giai đoạn 2: Model & Views (Odoo)** | Kế thừa `crm.lead` thêm 6 trường `x_social_*`, mở rộng Form View (và Search/List View nếu cần), khai báo cấu hình hệ thống. | Cài đặt thành công addon trên Odoo, hiển thị đầy đủ tab/group Social Info trên CRM Deal. |
| **Giai đoạn 3: REST API & Bảo mật** | Xây dựng HTTP Controller cho `POST /social_deal/create` và `OPTIONS` (CORS preflight), validate payload, kiểm tra API Key, tạo bản ghi `crm.lead`. | Endpoint hoạt động ổn định, trả đúng HTTP status code và JSON response chuẩn. |
| **Giai đoạn 4: Kiểm thử (Testing)** | Test các luồng hợp lệ, thiếu field, sai định dạng, sai/thiếu API Key, test CORS từ trình duyệt/origin giả lập. | Checklist test pass 100%, không phát sinh lỗi 500 ngoài ý muốn. |
| **Giai đoạn 5: Tài liệu & Demo** | Hoàn thiện `README.md`, API Docs, xuất Postman Collection và chuẩn bị kịch bản demo end-to-end. | Bộ deliverables hoàn chỉnh sẵn sàng bàn giao. |

---

## 3. Chi tiết kỹ thuật cần chuẩn bị

### 3.1. Cấu trúc thư mục Odoo Addon đề xuất
```text
social_crm_deal/
├── __init__.py
├── __manifest__.py
├── controllers/
│   ├── __init__.py
│   └── social_deal_controller.py
├── models/
│   ├── __init__.py
│   └── crm_lead.py
├── views/
│   └── crm_lead_views.xml
├── data/
│   └── ir_config_parameter_data.xml   # Khai báo key cấu hình mẫu (API Key, Allowed Origins)
├── security/
│   └── ir.model.access.csv            # Nếu có thêm model phụ trợ
└── README.md
```

### 3.2. Thiết kế dữ liệu trên `crm.lead`
Kế thừa `_inherit = 'crm.lead'` và bổ sung 6 custom fields:

| Tên Field | Kiểu dữ liệu | Mô tả & Ghi chú |
| :--- | :--- | :--- |
| `x_social_platform` | `Selection` hoặc `Char` | Nền tảng nguồn (ví dụ: `facebook`, `tiktok`, `other`). Nên dùng `Selection` hoặc chuẩn hóa lowercase khi nhận từ API. |
| `x_social_profile_name` | `Char` | Tên hiển thị tài khoản/profile của khách hàng. |
| `x_social_profile_url` | `Char` | Link trang cá nhân khách hàng (hiển thị với `widget="url"` trên Form View). |
| `x_social_post_url` | `Char` | Link bài đăng/video liên quan (`widget="url"`). |
| `x_social_page_url` | `Char` | Link Fanpage/kênh nguồn (`widget="url"`). |
| `x_social_post_text` | `Text` | Nội dung bài đăng hoặc bình luận gốc của khách hàng. |

**Giao diện (Views):**
* Kế thừa `crm.crm_lead_view_form`: thêm một `<page string="Social Info">` trong `<notebook>` (hoặc một `<group>` riêng) chứa 6 trường trên để đội Sales dễ tra cứu và bấm trực tiếp vào link.
* *(Tùy chọn)* Kế thừa Search View để cho phép lọc Deal theo `x_social_platform`.

### 3.3. Đặc tả REST API (`POST /social_deal/create`)

**1. Authentication & CORS:**
* **API Key:** Truyền qua Header `X-API-Key: <your_api_key>`. Giá trị cấu hình lưu trong `ir.config_parameter` (ví dụ key: `social_crm_deal.api_key`).
* **CORS:**
  * Cấu hình danh sách domain được phép trong `ir.config_parameter` (ví dụ `social_crm_deal.allowed_origins` chứa `https://www.facebook.com,https://www.tiktok.com,http://localhost:3000`).
  * Hỗ trợ method `OPTIONS` (preflight request) trả về `204 No Content` kèm các header `Access-Control-Allow-Origin` (khớp động theo origin hợp lệ), `Access-Control-Allow-Methods: POST, OPTIONS`, `Access-Control-Allow-Headers: Content-Type, X-API-Key`.

**2. Request Payload mẫu (JSON):**
```json
{
  "name": "Quan tâm sản phẩm A - Facebook",
  "contact_name": "Nguyễn Văn A",
  "email_from": "vana@example.com",
  "phone": "0901234567",
  "x_social_platform": "facebook",
  "x_social_profile_name": "Nguyen Van A",
  "x_social_profile_url": "https://facebook.com/nguyenvana",
  "x_social_post_url": "https://facebook.com/page/posts/123456",
  "x_social_page_url": "https://facebook.com/page",
  "x_social_post_text": "Shop tư vấn giúp mình gói dịch vụ này nhé!"
}
```
*(Lưu ý: Nếu client không truyền `name`, controller có thể tự sinh tên mặc định như `Social Deal - <x_social_profile_name> (<x_social_platform>)` để tránh lỗi bắt buộc của `crm.lead`.)*

**3. Response chuẩn:**
* **Thành công (`201 Created`):**
```json
{
  "status": "success",
  "message": "CRM Deal created successfully",
  "data": {
    "lead_id": 42,
    "name": "Quan tâm sản phẩm A - Facebook"
  }
}
```
* **Lỗi xác thực (`401 Unauthorized`):** Thiếu hoặc sai `X-API-Key`.
* **Lỗi dữ liệu (`400 Bad Request`):** JSON không hợp lệ, thiếu trường bắt buộc, hoặc giá trị `x_social_platform` / URL không đúng định dạng.
* **Lỗi hệ thống (`500 Internal Server Error`):** Ghi log chi tiết bằng `_logger.exception(...)` phía server và trả thông báo lỗi an toàn cho client.

---

## 4. Kế hoạch kiểm thử (Test Cases Checklist)

- [ ] **TC01 - Cài đặt & Giao diện:** Cài addon không lỗi, mở CRM Deal thấy đủ 6 trường `x_social_*` và click được URL.
- [ ] **TC02 - Happy Path:** Gửi `POST /social_deal/create` kèm đúng `X-API-Key` và đầy đủ JSON $\rightarrow$ nhận `201`, kiểm tra trong Odoo thấy bản ghi mới khớp 100% dữ liệu.
- [ ] **TC03 - Thiếu/Sai API Key:** Gửi request không có header `X-API-Key` hoặc key sai $\rightarrow$ nhận `401 Unauthorized`, không có bản ghi rác nào được tạo.
- [ ] **TC04 - Validation lỗi:** Gửi JSON rỗng, sai cú pháp JSON, hoặc sai nền tảng/URL $\rightarrow$ nhận `400 Bad Request` kèm thông báo lỗi rõ ràng.
- [ ] **TC05 - Kiểm thử CORS:** Gửi request `OPTIONS` và `POST` với header `Origin` thuộc whitelist $\rightarrow$ trả về đúng `Access-Control-Allow-Origin`; thử với `Origin` lạ $\rightarrow$ không cấp quyền CORS.
- [ ] **TC06 - Ký tự đặc biệt & Tiếng Việt:** Gửi nội dung `x_social_post_text` có dấu tiếng Việt, emoji, xuống dòng $\rightarrow$ lưu và hiển thị nguyên vẹn trên Odoo.

---

## 5. Checklist bàn giao (Deliverables)
1. **Source code Addon:** Sạch sẽ, chuẩn PEP 8, không hardcode API Key nhạy cảm trong code.
2. **API Docs (`README.md` + Postman Collection):** Ghi rõ hướng dẫn cài đặt addon, cách cấu hình System Parameters (`api_key`, `allowed_origins`), bảng mô tả field, ví dụ `curl` và JSON response cho từng mã lỗi.
3. **Kịch bản Demo (3–5 phút):**
   * Show cấu hình API Key & Allowed Origins trong Odoo Settings.
   * Gọi API bằng Postman (hoặc snippet JS chạy thử từ console trình duyệt để chứng minh CORS hoạt động).
   * F5 giao diện Odoo CRM Pipeline/Form View để đối chiếu Deal vừa tạo cùng 6 trường Social.