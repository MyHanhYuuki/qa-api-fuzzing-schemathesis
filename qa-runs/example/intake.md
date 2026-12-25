# Tiếp nhận của feature example

Phiếu tiếp nhận mẫu của bộ test mẫu: fuzz các operation danh mục của Toolshop bản `sprint5-with-bugs`, so với bản `sprint5`, và thuộc tính giỏ hàng trên `sprint5`, chạy cục bộ.

- **Feature**: `example`
- **Topic**: `api-fuzzing-schemathesis`
- **Đích được phép**: `http://127.0.0.1:8091` (sprint5-with-bugs), `http://127.0.0.1:8092` (sprint5), theo `qa-targets.json`
- **Chốt HITL #0**: <ngày, người duyệt>

## Phạm vi

- Trong phạm vi: 20 operation danh mục (products 7, brands 6, categories 7) của bản with-bugs, triage mọi phát hiện; 19 operation chung chạy trên sprint5 làm đối chiếu; 6 operation giỏ hàng của sprint5 chỉ khảo sát; thuộc tính PR-1, PR-2 (with-bugs), PR-5 (sprint5); đối chứng âm NC-1 → NC-4.
- Ngoài phạm vi: giao diện web, người dùng, hoá đơn, thanh toán, route ngoài đặc tả (`/logs/laravel.log` của bản with-bugs), hiệu năng.
- Tài khoản: vai admin (demo của Toolshop), email và mật khẩu chỉ ở biến môi trường `TS_EMAIL`, `TS_PASSWORD`.
