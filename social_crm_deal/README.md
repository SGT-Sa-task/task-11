# Social CRM Deal (`social_crm_deal`)

> **Odoo 19 Community & Enterprise Addon**  
> Tích hợp REST API tự động nhận dữ liệu khách hàng tiềm năng từ mạng xã hội (Facebook, TikTok,...) và tạo CRM Deal (`crm.lead`) trong Odoo, bảo mật bằng API Key và hỗ trợ CORS an toàn.

---

## 1. Giới thiệu tổng quan (Overview)

Module `social_crm_deal` cung cấp giải pháp tiếp nhận lead/deal tự động từ các nền tảng mạng xã hội:
- **Tự động hóa phễu bán hàng**: Tiếp nhận bình luận, tin nhắn, bài đăng từ Facebook và TikTok thông qua REST API endpoint chuẩn.
- **Kế thừa `crm.lead`**: Bổ sung 6 trường thông tin mạng xã hội tùy biến (`x_social_*`), tự động liên kết tài khoản mạng xã hội của khách hàng vào Deal.
- **Giao diện thân thiện**: Thêm tab riêng biệt **Social Info** trên form view CRM Lead/Opportunity, hỗ trợ bấm trực tiếp vào URL trang cá nhân và bài viết (`widget="url"`).
- **Tìm kiếm & Phân nhóm tiện lợi**: Mở rộng Search View cho phép lọc và nhóm (group by) Deal theo nền tảng mạng xã hội (`x_social_platform`).
- **Bảo mật & CORS**: Xác thực bằng `X-API-Key` qua System Parameters (`ir.config_parameter`), kiểm soát danh sách tên miền được phép gọi API (whitelist CORS) an toàn cho trình duyệt/web extension.
- **Hỗ trợ đa ngôn ngữ & UTF-8**: Xử lý trọn vẹn văn bản tiếng Việt có dấu, ký tự xuống dòng và emoji.

---

## 2. Cấu trúc Module (Directory Structure)

```text
social_crm_deal/
├── __init__.py
├── __manifest__.py
├── controllers/
│   ├── __init__.py
│   └── social_deal_controller.py      # HTTP & REST API endpoint /social_deal/create
├── data/
│   └── ir_config_parameter_data.xml    # Giá trị cấu hình mặc định (API Key, Allowed Origins)
├── models/
│   ├── __init__.py
│   └── crm_lead.py                     # Kế thừa crm.lead thêm 6 custom fields
├── views/
│   └── crm_lead_views.xml              # Mở rộng Form View (Social Info tab) & Search View
├── tests/
│   ├── __init__.py
│   └── test_social_deal.py             # Bộ test TransactionCase TC01 - TC06
├── postman_collection.json             # Bộ test API Postman v2.1.0 sẵn sàng import
└── README.md                           # Tài liệu hướng dẫn chi tiết
```

---

## 3. Danh sách trường dữ liệu mới trên `crm.lead`

| Tên trường (Technical Name) | Kiểu dữ liệu | Nhãn hiển thị | Mô tả chi tiết |
| :--- | :--- | :--- | :--- |
| `x_social_platform` | `Selection` | **Social Platform** | Nền tảng nguồn: `facebook` (Facebook), `tiktok` (TikTok), `other` (Other). Có index để tối ưu tìm kiếm. |
| `x_social_profile_name` | `Char` | **Social Profile Name** | Tên hiển thị tài khoản/profile của khách hàng trên mạng xã hội. |
| `x_social_profile_url` | `Char` | **Social Profile URL** | Đường dẫn trực tiếp đến trang cá nhân của khách hàng (`widget="url"`). |
| `x_social_post_url` | `Char` | **Social Post URL** | Đường dẫn trực tiếp đến bài viết/video/bình luận gốc (`widget="url"`). |
| `x_social_page_url` | `Char` | **Social Page URL** | Đường dẫn trực tiếp đến Fanpage, Channel hoặc Nhóm (`widget="url"`). |
| `x_social_post_text` | `Text` | **Social Post Content** | Nội dung bài đăng, bình luận hoặc tin nhắn gốc từ khách hàng. |

---

## 4. Hướng dẫn cài đặt & Cấu hình (Installation & Configuration)

### 4.1. Cài đặt Addon
1. Sao chép thư mục `social_crm_deal` vào thư mục addons của Odoo (hoặc cấu hình đường dẫn `addons_path` trong file `odoo.conf`).
2. Khởi động lại Odoo server.
3. Kích hoạt chế độ **Developer Mode** trong Odoo (`Settings` $\rightarrow$ cuộn xuống chọn **Activate the developer mode**).
4. Vào menu **Apps** $\rightarrow$ chọn **Update Apps List**.
5. Tìm kiếm module `Social CRM Deal` (hoặc kỹ thuật: `social_crm_deal`) và bấm **Activate**.

### 4.2. Cấu hình tham số hệ thống (System Parameters)
Module đã được nạp sẵn 2 tham số hệ thống qua file `data/ir_config_parameter_data.xml`. Để điều chỉnh:
1. Vào **Settings** $\rightarrow$ **Technical** $\rightarrow$ **Parameters** $\rightarrow$ **System Parameters**.
2. Tìm và cấu hình các key sau:

| Key | Giá trị mặc định | Ý nghĩa & Hướng dẫn |
| :--- | :--- | :--- |
| `social_crm_deal.api_key` | `demo_secret_key_123456` | Mã khóa bảo mật bí mật dùng để xác thực request API qua header `X-API-Key`. Nên thay đổi bằng chuỗi ngẫu nhiên có độ bảo mật cao trên môi trường Production. |
| `social_crm_deal.allowed_origins` | `https://www.facebook.com,https://www.tiktok.com,http://localhost:3000` | Danh sách tên miền (origins) được phép gọi API (phục vụ CORS), phân tách bằng dấu phẩy `,`. Hỗ trợ các web app hoặc browser extension chạy tại localhost. |

---

## 5. Đặc tả chi tiết REST API (`/social_deal/create`)

### 5.1. Thông tin chung
- **URL Endpoint:** `http://<your-odoo-domain>/social_deal/create`
- **HTTP Methods:** `POST`, `OPTIONS`
- **Authentication:** Header `X-API-Key`
- **Content-Type:** `application/json`

---

### 5.2. OPTIONS Preflight Request (CORS)
Trình duyệt web sẽ tự động gửi request `OPTIONS` trước khi gửi `POST` nếu gọi từ Javascript frontend / Browser Extension.

#### Request Headers:
```http
OPTIONS /social_deal/create HTTP/1.1
Host: localhost:8069
Origin: http://localhost:3000
Access-Control-Request-Method: POST
Access-Control-Request-Headers: Content-Type, X-API-Key
```

#### Response:
- **Nếu `Origin` nằm trong whitelist (`social_crm_deal.allowed_origins`):**
  - **HTTP Status:** `204 No Content`
  - **Headers:**
    ```http
    Access-Control-Allow-Origin: http://localhost:3000
    Access-Control-Allow-Methods: POST, OPTIONS
    Access-Control-Allow-Headers: Content-Type, X-API-Key
    Access-Control-Max-Age: 86400
    ```
- **Nếu `Origin` không thuộc whitelist:**
  - **HTTP Status:** `403 Forbidden` (Không trả về header `Access-Control-Allow-Origin`).

---

### 5.3. POST Create Deal Request

#### Headers:
```http
POST /social_deal/create HTTP/1.1
Host: localhost:8069
Content-Type: application/json
X-API-Key: demo_secret_key_123456
Origin: https://www.facebook.com
```

#### Request Body Schema (JSON):
| Trường (Field) | Kiểu | Bắt buộc | Mô tả |
| :--- | :--- | :--- | :--- |
| `name` | `string` | Không | Tiêu đề Deal CRM. Nếu để trống, hệ thống tự sinh theo định dạng: `Social Deal - <x_social_profile_name> (<x_social_platform>)`. |
| `contact_name` | `string` | Khuyên dùng | Tên người liên hệ / khách hàng. |
| `email_from` | `string` | Không | Địa chỉ Email của khách hàng. |
| `phone` | `string` | Không | Số điện thoại liên hệ (Odoo 19 hợp nhất `phone` & `mobile`). |
| `x_social_platform` | `string` | Có thể | Nền tảng nguồn (`facebook`, `tiktok`, hoặc `other`). |
| `x_social_profile_name` | `string` | Khuyên dùng | Tên tài khoản mạng xã hội. |
| `x_social_profile_url` | `string` | Không | Link trang cá nhân (phải có format URL hợp lệ `http://` hoặc `https://`). |
| `x_social_post_url` | `string` | Không | Link bài đăng/bình luận (phải có format URL hợp lệ). |
| `x_social_page_url` | `string` | Không | Link Fanpage/Channel (phải có format URL hợp lệ). |
| `x_social_post_text` | `string` | Không | Nội dung bài viết, comment gốc (hỗ trợ tiếng Việt đầy đủ dấu và emoji). |

*Lưu ý:* Phải có ít nhất một trong các trường sau để định danh deal: `name`, `x_social_profile_name`, hoặc `contact_name`.

---

### 5.4. Các mã phản hồi chuẩn (Response Status Codes)

#### 1. Thành công (`201 Created`):
```json
{
  "status": "success",
  "message": "CRM Deal created successfully",
  "data": {
    "lead_id": 42,
    "name": "Khách hàng hỏi gói dịch vụ Premium - Facebook"
  }
}
```

#### 2. Sai hoặc thiếu API Key (`401 Unauthorized`):
```json
{
  "status": "error",
  "message": "Unauthorized: Invalid or missing API Key"
}
```

#### 3. Dữ liệu không hợp lệ (`400 Bad Request`):
- *Khi payload rỗng hoặc JSON sai cú pháp:*
  ```json
  {
    "status": "error",
    "message": "Bad Request: Empty request body"
  }
  ```
- *Khi giá trị `x_social_platform` không thuộc danh sách cho phép:*
  ```json
  {
    "status": "error",
    "message": "Bad Request: Invalid 'x_social_platform' value 'instagram'. Allowed: facebook, other, tiktok"
  }
  ```
- *Khi định dạng URL không hợp lệ:*
  ```json
  {
    "status": "error",
    "message": "Bad Request: Invalid URL format for field 'x_social_post_url'"
  }
  ```
- *Khi thiếu thông tin định danh:*
  ```json
  {
    "status": "error",
    "message": "Bad Request: Missing required data to identify deal. Provide at least 'name', 'x_social_profile_name', or 'contact_name'."
  }
  ```

#### 4. Lỗi máy chủ (`500 Internal Server Error`):
```json
{
  "status": "error",
  "message": "Internal Server Error: Failed to create deal"
}
```

---

## 6. Ví dụ gọi API bằng `curl` (Ready-to-use cURL Commands)

### 6.1. Kiểm tra CORS Preflight (OPTIONS)
```bash
curl -i -X OPTIONS http://localhost:8069/social_deal/create \
  -H "Origin: http://localhost:3000" \
  -H "Access-Control-Request-Method: POST" \
  -H "Access-Control-Request-Headers: Content-Type, X-API-Key"
```

### 6.2. Tạo Deal thành công từ Facebook (Happy Path với tiếng Việt & Emoji)
```bash
curl -i -X POST http://localhost:8069/social_deal/create \
  -H "Content-Type: application/json" \
  -H "X-API-Key: demo_secret_key_123456" \
  -H "Origin: https://www.facebook.com" \
  -d '{
    "name": "Khách hàng hỏi gói giải pháp Odoo - Facebook",
    "contact_name": "Nguyễn Văn An",
    "email_from": "nguyenvanan@example.com",
    "phone": "0901234567",
    "x_social_platform": "facebook",
    "x_social_profile_name": "Nguyen Van An (FB Pro)",
    "x_social_profile_url": "https://www.facebook.com/nguyenvanan.profile",
    "x_social_post_url": "https://www.facebook.com/saigontrade/posts/101589123456",
    "x_social_page_url": "https://www.facebook.com/saigontrade",
    "x_social_post_text": "Chào SaigonTrade! Mình quan tâm đến giải pháp Odoo CRM cho doanh nghiệp SME. Vui lòng tư vấn giúp mình bảng giá nhé! 🚀 Cảm ơn shop! ✨"
  }'
```

### 6.3. Tạo Deal từ TikTok không truyền trường `name` (Tự động sinh tên)
```bash
curl -i -X POST http://localhost:8069/social_deal/create \
  -H "Content-Type: application/json" \
  -H "X-API-Key: demo_secret_key_123456" \
  -H "Origin: https://www.tiktok.com" \
  -d '{
    "contact_name": "Lê Thị Cúc",
    "email_from": "cucle@example.vn",
    "phone": "0988765432",
    "x_social_platform": "tiktok",
    "x_social_profile_name": "cucle_official",
    "x_social_profile_url": "https://www.tiktok.com/@cucle_official",
    "x_social_post_text": "Video hữu ích quá ạ! Đặt hàng như thế nào shop ơi? 🎉"
  }'
```

### 6.4. Thử nghiệm gọi API không có API Key (401 Unauthorized)
```bash
curl -i -X POST http://localhost:8069/social_deal/create \
  -H "Content-Type: application/json" \
  -d '{
    "contact_name": "Test Unauthorized",
    "x_social_platform": "facebook"
  }'
```

---

## 7. Mẫu tích hợp JavaScript Frontend / Browser Extension (CORS Fetch Snippet)

Đoạn mã JavaScript dưới đây có thể chạy trực tiếp trong Console của trình duyệt (ví dụ đang mở tab `http://localhost:3000` hoặc trang thuộc whitelist CORS) để kiểm chứng CORS và gửi dữ liệu:

```javascript
async function sendSocialLeadToOdoo() {
  const odooApiUrl = "http://localhost:8069/social_deal/create";
  const apiKey = "demo_secret_key_123456";

  const payload = {
    name: "Lead từ Chrome Extension - " + new Date().toLocaleTimeString(),
    contact_name: "Hoàng Minh Tuấn",
    email_from: "tuanhm@example.com",
    phone: "0977112233",
    x_social_platform: "facebook",
    x_social_profile_name: "Tuan Hoang FB",
    x_social_profile_url: "https://www.facebook.com/tuanhoang.fb",
    x_social_post_url: "https://www.facebook.com/saigontrade/posts/998877",
    x_social_page_url: "https://www.facebook.com/saigontrade",
    x_social_post_text: "Tư vấn cho mình gói phần mềm quản trị bán hàng nhé! 💼📦"
  };

  try {
    const response = await fetch(odooApiUrl, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "X-API-Key": apiKey
      },
      body: JSON.stringify(payload)
    });

    const result = await response.json();
    console.log("Response status:", response.status);
    console.log("Server response:", result);
    return result;
  } catch (error) {
    console.error("Gặp lỗi khi gửi Lead sang Odoo:", error);
  }
}

// Thực thi
sendSocialLeadToOdoo();
```

---

## 8. Hướng dẫn sử dụng Postman Collection

File `postman_collection.json` nằm ngay trong thư mục gốc của module.
1. Mở ứng dụng **Postman**.
2. Nhấn nút **Import** ở góc trên bên trái.
3. Kéo thả file `social_crm_deal/postman_collection.json` vào.
4. Chọn collection **Social CRM Deal API**.
5. Trong tab **Variables**, tùy chỉnh giá trị:
   - `base_url`: Địa chỉ Odoo server (mặc định: `http://localhost:8069`).
   - `api_key`: API key cấu hình trong Odoo (mặc định: `demo_secret_key_123456`).
6. Chạy từng request trong bộ 7 kịch bản kiểm thử:
   - `1. OPTIONS Preflight - Allowed Origin (CORS)`
   - `2. OPTIONS Preflight - Disallowed Origin (CORS)`
   - `3. POST Create Deal - Happy Path (Facebook with Vietnamese & Emojis)`
   - `4. POST Create Deal - Happy Path (TikTok with Auto-Generated Name)`
   - `5. POST Create Deal - Missing API Key (401 Unauthorized)`
   - `6. POST Create Deal - Invalid API Key (401 Unauthorized)`
   - `7. POST Create Deal - Invalid JSON Payload (400 Bad Request)`

---

## 9. Hướng dẫn chạy Automated Tests (Odoo TransactionCase)

Module tích hợp bộ test `TestSocialDeal` tại `social_crm_deal/tests/test_social_deal.py` bao phủ toàn diện 6 ca kiểm thử:
- **TC01**: Kiểm tra ORM CRUD cho 6 trường `x_social_*` trên `crm.lead`.
- **TC02**: Kiểm tra luồng tạo deal thành công qua controller logic (Facebook & fallback tên tự động cho TikTok).
- **TC03**: Kiểm tra từ chối 401 khi thiếu hoặc sai API Key.
- **TC04**: Kiểm tra validation lỗi 400 (body rỗng, sai JSON syntax, sai platform, sai format URL, thiếu dữ liệu định danh).
- **TC05**: Kiểm tra CORS headers cho allowed origin vs disallowed origin trên cả method OPTIONS và POST.
- **TC06**: Kiểm tra toàn vẹn mã hóa UTF-8 cho tiếng Việt có dấu và emoji.

### Lệnh chạy test trên Odoo CLI:
```bash
python3 odoo-bin -c /path/to/odoo.conf -d <database_name> -i social_crm_deal --test-enable --stop-after-init
```

---

## 10. Kịch bản Demo thực tế (3 - 5 phút Walkthrough Script)

Dưới đây là kịch bản demo mẫu cho buổi báo cáo sản phẩm hoặc nghiệm thu:

### Bước 1: Giới thiệu cấu hình hệ thống (1 phút)
1. Đăng nhập vào Odoo bằng tài khoản Administrator.
2. Điều hướng tới **Settings** $\rightarrow$ **Technical** $\rightarrow$ **System Parameters**.
3. Cho người xem thấy 2 tham số:
   - `social_crm_deal.api_key`: `demo_secret_key_123456`
   - `social_crm_deal.allowed_origins`: `https://www.facebook.com,https://www.tiktok.com,http://localhost:3000`
4. Giải thích cơ chế bảo mật: Chỉ các ứng dụng có đúng API Key và gửi từ các domain hợp lệ mới có thể tương tác với hệ thống.

### Bước 2: Bắn API tạo Deal tự động (1 - 2 phút)
1. Mở Postman (hoặc mở Terminal chạy lệnh `curl` ở mục 6.2).
2. Gửi request `POST /social_deal/create` với nội dung tiếng Việt có emoji và link Facebook.
3. Cho người xem thấy kết quả trả về `HTTP 201 Created` cùng payload JSON chứa `lead_id`.
4. Tiếp tục thử gửi request sai `X-API-Key` $\rightarrow$ cho thấy server trả về `HTTP 401 Unauthorized` ngay lập tức, ngăn chặn tấn công trái phép.

### Bước 3: Kiểm chứng kết quả trên giao diện Odoo CRM (1 - 2 phút)
1. Chuyển sang giao diện Odoo, vào ứng dụng **CRM** $\rightarrow$ xem Kanban view của Pipeline.
2. Thấy Deal mới vừa được tạo xuất hiện ngay ở cột đầu tiên (New).
3. Bấm mở Deal:
   - Thấy tên Deal, thông tin liên hệ (`contact_name`, `email_from`, `phone`) được điền chính xác.
   - Chuyển sang tab **Social Info**: thấy đầy đủ 6 trường dữ liệu mạng xã hội.
   - Thử bấm vào link tại `x_social_profile_url` và `x_social_post_url` để chứng minh widget URL hoạt động trơn tru.
   - Kiểm tra trường `x_social_post_text` hiển thị trọn vẹn tiếng Việt có dấu cùng các emoji sinh động không bị lỗi font hay mất ký tự.
4. Quay lại search bar của CRM, gõ filter theo Social Platform hoặc Group By theo Social Platform để thấy khả năng thống kê và phân loại lead từ đa kênh.
