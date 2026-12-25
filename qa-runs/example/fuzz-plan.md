# Kế hoạch fuzz: example

Phạm vi, cấu hình Schemathesis, thuộc tính, đối chứng âm và so hai bản của feature `example` (bộ test mẫu của code mẫu).

- **Chốt HITL #2**: <YYYY-MM-DD, người duyệt>
- **Hệ thống**: `testsmith-io/practice-software-testing` release 2.5, commit `9e7736c3`; ảnh và digest ở `sut/sources.json`
- **Đặc tả**: `sprint5-with-bugs` (OpenAPI 3.0.0, 57 operation) và `sprint5` (OpenAPI 3.2.0), URL theo commit và SHA-256 ở `sut/sources.json`
- **Câu hỏi liên quan**: Q1 → Q6

## 1. Phạm vi từng bản

| Bản | Vai (`triage` / `reference`) | Bộ lọc (một loại) | Số operation | Operation khảo sát | Lý do |
|---|---|---|---|---|---|
| with-bugs | triage | `include_path_regex` `^/(products\|brands\|categories)` | 20 | `POST /products` | Bản có lỗi cài sẵn: mọi phát hiện cần dòng triage; `POST /products` chỉ khảo sát (mục 2) |
| sprint5 | reference | `include_name`: 19 operation chung và 6 operation giỏ hàng | 25 | 6 operation `/carts` | Đối chiếu cho `diff_versions.py`; bản with-bugs không có giỏ hàng |

Danh sách operation từng bản: `fuzz/scope.json`, feature `example`.

## 2. Cấu hình Schemathesis

| FR | Bản | Tài khoản (vai) | Seed | `-n` | Pha | Check, loại trừ (quyết định) | Ngưỡng số ca (FG-05) | TC |
|---|---|---|---|---|---|---|---|---|
| FR-01 | with-bugs | admin (Q1) | 42 | 50 | examples, coverage, fuzzing, stateful | all; không loại trừ | 400 | TC-004 |
| FR-02 | sprint5 | admin (Q1) | 42 | 50 | examples, coverage, fuzzing, stateful | all; không loại trừ | 500 | TC-005 |

- Operation dự kiến chỉ nhận 4xx: sprint5 dùng id ULID sinh mới mỗi lần seed nên operation có tham số id chỉ nhận 404; sprint5 có vai `reference`, operation đó ghi "không so được"; giỏ hàng chỉ khảo sát (FZ-09).
- `POST /products` của with-bugs không có ca được nhận ở lần nháp đầu (mọi ca 422: `brand_id`, `category_id`, `product_image_id` do fuzz sinh không tồn tại); bộ mẫu xếp operation này vào khảo sát, đồ án cấp dữ liệu (ví dụ trong đặc tả hay hook sinh id có thật) để kiểm thật (FZ-09).

## 3. Thuộc tính

| PR | Thuộc tính | Oracle (AC, Qn) | Bản | Chiến lược sinh | Settings (`max_examples`, `stateful_step_count`) | TC |
|---|---|---|---|---|---|---|
| PR-1 | Lọc theo khoảng giá chỉ trả giá trong khoảng | AC-3; Q2 | with-bugs | `low` 0–200, độ rộng 0–100, trang 1–3 | 30 | TC-002 |
| PR-2 | Sắp xếp theo giá tăng không giảm, kể cả qua trang | AC-2 | with-bugs | brand (không có hay một brand của danh sách), trang 1–6 | 30 | TC-001 |
| PR-5 | Giỏ hàng khớp mô hình sau mỗi bước | AC-4; Q3, Q4 | sprint5 | state machine: thêm (5 sản phẩm đầu, số lượng 1–5), gán (1–10), xoá | 30, 10 | TC-003 |

- Mô hình tham chiếu của state machine: thêm sản phẩm đã có thì cộng dồn, gán thì thay, xoá thì bỏ dòng; tổng bằng số lượng nhân `product.price` (Q3, Q4).

## 4. Đối chứng âm

| NC | Phá gì | Phải thấy (tập chữ ký hay ví dụ thu nhỏ) | Bản | TC |
|---|---|---|---|---|
| NC-1 | Bản sao tạm của đặc tả: schema 200 của `GET /products/{productId}` đòi trường giả `nc1_fake_field` | Lần phá thêm đúng `ST108 GET /products/{productId}` so với lần đối chứng | with-bugs | TC-006 |
| NC-2 | Proxy trả 500 cho `GET /brands/{brandId}` (regex loại `/brands/search`) | Lần phá thêm đúng `ST101 GET /brands/{brandId}` | with-bugs | TC-007 |
| NC-3 | Oracle PR-2 đảo chiều (`QA_NC=NC-3`) | PR-2 đỏ, ví dụ thu nhỏ `brand=None, page=1` | with-bugs | TC-008 |
| NC-4 | Mô hình PR-5 gán thay vì cộng dồn (`QA_NC=NC-4`) | PR-5 đỏ, chuỗi tối giản thêm rồi thêm cùng sản phẩm | sprint5 | TC-009 |

## 5. So hai bản

- Giao operation: 19 operation danh mục (with-bugs có thêm `GET /categories/{categoryId}`); giỏ hàng chỉ có ở sprint5, không có đối chiếu.
- Kết quả là bằng chứng phụ, ghi ở cột "Bản" của triage (FZ-15); `scripts/diff_versions.py` sinh `diff-versions.md`.

## 6. Giới hạn đã biết

- PR-5 và giỏ hàng chỉ chạy trên sprint5; operation có id của sprint5 không có ca được nhận.
- Không gian đầu vào của PR-2 nhỏ (brand nhân 6 trang): 30 ví dụ gần như vét hết.
- PR-3, PR-4, PR-6 của danh sách thuộc tính chưa có trong bộ mẫu.

## 7. Ứng viên bug ngoài phạm vi

| Quan sát | Vì sao ngoài phạm vi | Đợt / topic nên nhận |
|---|---|---|
| O-01: bản with-bugs mở `GET /logs/laravel.log` (route ngoài đặc tả) | Fuzz chỉ theo đặc tả đã duyệt | Topic `security-web-api` |
| O-02: trang lỗi debug (500, 415) in lại header `Authorization` | Lộ thông tin khi lỗi, không thuộc oracle của AC | Topic `security-web-api` |

## Lịch sử thay đổi

| Ngày | Thay đổi | Lý do | Cổng |
|---|---|---|---|
| 2026-12-25 | Tạo bộ mẫu | Code mẫu của topic | |
