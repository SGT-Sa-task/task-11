---
trigger: model_decision
glob: "*.py, *.xml"
description: "Trách code lỗi cho các addon và test"
---

# Odoo 19 Addon Development

Khi code addon thì phải dảm bảo code tương thích với phiên bản Odoo 19.

## Core Odoo 19 Schema Rule: `res.partner`

- Từ phiên bản Odoo 19, trường `mobile` đã bị loại bỏ khỏi model `res.partner` và hợp nhất vào trường `phone`.
- Từ Odoo 18.0 trở đi, thẻ <tree> đã chính thức bị loại bỏ hoàn toàn và đổi tên thành thẻ <list>.
