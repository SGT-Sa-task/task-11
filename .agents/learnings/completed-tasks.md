# Task 9: Odoo Addon Tạo Deal Từ Danh Sách Contact

## 1. Thông Tin Tổng Quan
- **Module Name:** `crm_contact_bulk_deal`
- **Phiên bản:** Odoo 17.0+ (Tương thích 17.0, 18.0)
- **Mục tiêu:** Cho phép người dùng tick chọn nhiều bản ghi Contact (`res.partner`) từ List View, mở popup Wizard (`contact.create.deal.wizard`) để nhập thông tin chung (Deal Name, Amount, Notes, Event, Event Location) và tự động tạo hàng loạt CRM Deal (`crm.lead` với `type='opportunity'`).
- **Trạng thái:** Hoàn thành 100% (7/7 bước step-by-step).

## 2. Các Thành Phần Kỹ Thuật Đã Triển Khai

| Bước | Thành phần | File liên quan | Chi tiết thực hiện |
| :--- | :--- | :--- | :--- |
| **Bước 1** | Cấu trúc Module & Manifest | `crm_contact_bulk_deal/__init__.py`<br>`crm_contact_bulk_deal/__manifest__.py` | Khởi tạo đầy đủ cấu trúc chuẩn Odoo. Khai báo dependencies `base` và `crm`. Đặt thứ tự load file security trước views. |
| **Bước 2** | Model Extension | `crm_contact_bulk_deal/models/crm_lead.py` | Kế thừa `crm.lead` (`_inherit = 'crm.lead'`), bổ sung 2 trường `event_name` và `event_location` có bật `tracking=True`. |
| **Bước 3** | CRM Views | `crm_contact_bulk_deal/views/crm_lead_views.xml` | Kế thừa Form View `crm.crm_lead_view_form` chèn `event_name` & `event_location`. Kế thừa Tree View `crm.crm_case_tree_view_oppor` hiển thị `event_name` (optional="show"). |
| **Bước 4** | Wizard TransientModel | `crm_contact_bulk_deal/wizard/crm_contact_bulk_deal_wizard.py` | Tạo `contact.create.deal.wizard`, kiểm tra `partner_ids` và `amount >= 0`, tối ưu batch create qua 1 lệnh `create(lead_vals_list)`, gán `type='opportunity'`, kế thừa email/phone/mobile từ Contact, tuân thủ nghiêm ngặt i18n / Named Placeholders. |
| **Bước 5** | Wizard Views & Binding | `crm_contact_bulk_deal/wizard/crm_contact_bulk_deal_wizard_views.xml` | Form view cho Wizard với hotkey `q` (Tạo Deal), `x` (Hủy), notebook hiển thị danh sách partner đã chọn. Window Action binding vào `res.partner` List View Action Menu. |
| **Bước 6** | Security Access Rights | `crm_contact_bulk_deal/security/ir.model.access.csv` | Cấp quyền CRUD cho nhóm `base.group_user` và `sales_team.group_sale_salesman` cho model `contact.create.deal.wizard`. |
| **Bước 7** | Unit Tests & Documentation | `crm_contact_bulk_deal/tests/test_crm_contact_bulk_deal.py`<br>`crm_contact_bulk_deal/README.md`<br>`README.md` | Bộ test 5 cases (trường mở rộng, validation lỗi, tạo hàng loạt, action trả về), README chi tiết hướng dẫn cài đặt CLI/UI và ma trận nghiệm thu. |

## 3. Tuân Thủ Quy Chuẩn & Best Practices
- **i18n / Quy chuẩn Dịch thuật (`odoo-translation-rules.md`):** Sử dụng hàm `_()` cho 100% thông điệp cảnh báo, ngoại lệ (`UserError`, `ValidationError`). Tuyệt đối không dùng f-string hoặc positional `%s` trong `_()`. Sử dụng Named Placeholder `%(amount)s` truyền qua kwargs.
- **ORM Batching:** Gom toàn bộ dictionary của từng Contact và gọi `env['crm.lead'].create(lead_vals_list)` một lần duy nhất, tối ưu hiệu năng và query database.
- **Pipeline Visibility:** Đảm bảo `type='opportunity'` để các deal mới lập tức xuất hiện trên CRM Pipeline / Kanban.
