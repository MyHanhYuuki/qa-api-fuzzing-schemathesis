# Bug của feature toolshop-catalog-cart

Bug đã duyệt ở HITL #3 từ lần chạy chính thức `run-20261225T043259Z`: tám bug tìm bằng fuzz (FR-01, with-bugs) và ba bug tìm bằng thuộc tính, mỗi bug có lệnh tái hiện ≥ 2 lần trên bản vừa seed.

- **Feature**: `toolshop-catalog-cart`
- **Số bug**: 11 (BUG-01 → BUG-11), trạng thái `Deferred` (hệ thống mẫu không có đội sửa; pipeline mục 9)
- **Xác nhận**: chủ đồ án xác nhận 11 bug cùng severity và priority, 2026-12-25 (cổng HITL #3)
- **Môi trường**: with-bugs `testsmith/practice-software-testing-sprint5-with-bugs-api@sha256:20f0de57…f55dd`, đặc tả SHA-256 `4f3e8d5b…3f603`, seed 42, `-n` 50, Schemathesis 4.36.5; digest, SHA-256 đủ ở hồ sơ lần chạy
- **Tái hiện**: `python scripts/repro.py toolshop-catalog-cart <BUG-nn> --times=2` (ghi `evidence/bugs/<BUG-nn>/repro-output.txt`); bug cần dựng dữ liệu hay tìm bằng thuộc tính có thêm `repro-manual.txt`

| Bug | Tiêu đề | Chữ ký hay thuộc tính đại diện | TC | Trạng thái | AC | Severity | Priority | Bản | Id ca (lần chính thức) | Tái hiện |
|---|---|---|---|---|---|---|---|---|---|---|
| BUG-01 | [Danh sách sản phẩm] Lọc khoảng giá rỗng `between=&sort=0` trả 500 | `ST101 GET /products` | TC-004 | Deferred | AC-1 | Low | P3 | cả hai | EsoEEj | 2/2 |
| BUG-02 | [Tìm loại] Từ khoá có `(` (`q=000(`) trả 500 | `ST101 GET /categories/search` | TC-004 | Deferred | AC-1 | Medium | P2 | cả hai | UnV2Xw | 2/2 |
| BUG-03 | [Sản phẩm liên quan] Id không tồn tại trả 500 kèm trang lỗi debug (stack trace, đường dẫn tệp máy chủ) | `ST101 GET /products/{productId}/related` | TC-004 | Deferred | AC-1 | Medium | P2 | cả hai | zsUuZi | 2/2 (+ thủ công) |
| BUG-04 | [Sửa hãng, loại, sản phẩm] Khoá lạ trong thân trả 500 | `ST101 PUT /brands/{brandId}` | TC-004 | Deferred | AC-1 | Low | P3 | with-bugs | b7RKwx | 2/2 |
| BUG-05 | [Tìm hãng] Từ khoá Unicode có `@` trả 500 (cuối chuỗi stateful) | `ST101 Stateful tests` | TC-004 | Deferred | AC-1 | Medium | P2 | cả hai | lvwqop | 2/2 |
| BUG-06 | [Hãng] Chuỗi số trong `name`, `slug` được lưu và trả về kiểu số (`"0"` → `0`, `"007"` → `7`) | `ST108 POST /brands` | TC-004 | Deferred | AC-1 | Medium | P2 | chỉ with-bugs | Rq7y7A | 2/2 (thủ công) |
| BUG-07 | [Sửa hãng, loại, sản phẩm] Không có thân hay thân rác trả 200 thay vì 4xx | `ST201 PUT /brands/{brandId}` | TC-004 | Deferred | AC-1 | Low | P3 | with-bugs | 0WNNqf | 2/2 |
| BUG-08 | [Xoá hãng, sản phẩm] Không cần token: xoá thành công 204 | `ST203 DELETE /brands/{brandId}` | TC-004 | Deferred | AC-5 | Critical | P1 | with-bugs | AmIwLm | 2/2 (+ thủ công) |
| BUG-09 | [Tìm sản phẩm] Khớp cả mô tả: kết quả không chứa từ khoá trong tên | PR-6 | TC-011 | Deferred | AC-7 | Medium | P2 | with-bugs | ví dụ `keyword='adju'` | 2/2 (thủ công) |
| BUG-10 | [Lọc sản phẩm] `is_rental=false` trả đúng các sản phẩm cho thuê | PR-7a | TC-012 | Deferred | AC-8 | High | P2 | with-bugs | ví dụ `flag=False` | 2/2 (thủ công) |
| BUG-11 | [Lọc sản phẩm] Lọc theo hãng lẫn sản phẩm cho thuê | PR-7b | TC-013 | Deferred | AC-8 | High | P2 | with-bugs | ví dụ `by_brand` = hãng thứ nhất, trang 3 | 2/2 (thủ công) |

## Chi tiết

### BUG-01: lọc khoảng giá rỗng trả 500

- **Bước**: `curl -sS -H "Authorization: Bearer $TS_TOKEN" 'http://127.0.0.1:8091/products?between=&sort=0'`
- **Mong đợi**: 4xx hay bỏ qua tham số (Q15, AC-1). **Thực tế**: `500 {"message":"Something went wrong"}`, cả hai bản (O-07).
- **Severity**: Medium theo khung, hạ một bậc vì chỉ gặp khi sửa URL bằng tay (C-16) → Low; priority P3.

### BUG-02: tìm loại với ký tự `(` trả 500

- **Bước**: `curl -sS 'http://127.0.0.1:8091/categories/search?q=000%28'`
- **Mong đợi**: danh sách (có thể rỗng) hay 4xx. **Thực tế**: 500, cả hai bản. Ký tự `(` gõ được ở ô tìm kiếm nên không hạ bậc.

### BUG-03: id không tồn tại ở sản phẩm liên quan trả 500 và trang lỗi debug

- **Bước**: `curl -sS http://127.0.0.1:8091/products/200/related` (id không tồn tại); ca của fuzz dùng id vượt cỡ `2537205948779683905536`. Lệnh và kết quả ở `repro-output.txt`, `repro-manual.txt`.
- **Mong đợi**: 404 như `GET /products/200`. **Thực tế**: 500, thân là trang lỗi HTML khoảng 863 KB có mục "Stack Trace" và đường dẫn thư mục `laravel/framework` của máy chủ (chế độ debug đang bật), 2/2; sprint5 cũng 500 với id không tồn tại. Chỉ ghi số byte và việc có "Stack Trace" ở bằng chứng.
- **Severity**: Low theo khung (sửa URL bằng tay) nhưng nâng lên Medium vì lộ thông tin nội bộ; kiểm sâu chế độ debug thuộc đợt bảo mật.

### BUG-04: `PUT` với khoá lạ trong thân trả 500

- **Bước**: lệnh `curl` ở `evidence/bugs/BUG-04/repro-output.txt` (thân JSON có khoá rỗng, khoá Unicode); cùng dấu hiệu ở `PUT /categories/{categoryId}` (`{"": null}`) và `PUT /products/{productId}` (chữ ký gộp ở `triage.md`).
- **Mong đợi**: bỏ qua khoá lạ hay 422. **Thực tế**: 500. Chỉ quản trị gửi được thân như vậy, phải tự dựng request → Low, P3.

### BUG-05: tìm hãng với chuỗi Unicode có `@` trả 500

- **Bước**: `curl -sS 'http://127.0.0.1:8091/brands/search?q=%C3%84%C3%B0%F1%B9%BA%9A%C3%8Dp%C3%93%C2%BE%C3%B7P%40'`
- **Mong đợi**: danh sách hay 4xx. **Thực tế**: 500 ở cả hai bản. Có thể chung nguyên nhân với BUG-02 (tìm kiếm với ký tự đặc biệt, cũng có ở cả hai bản); giữ riêng vì khác operation và chưa có bằng chứng chung nguyên nhân.

### BUG-06: chuỗi số của hãng trả về kiểu số

- **Bước** (token qua biến): `POST /brands` thân `{"name": "0", "slug": "so-khong"}` rồi `GET /brands/<id>`; lệnh ở `evidence/bugs/BUG-06/repro-manual.txt`.
- **Mong đợi**: `name`, `slug` là chuỗi như đã gửi (đặc tả, AC-1). **Thực tế**: with-bugs trả `"name": 0` ở cả phản hồi 201 và `GET`, 2/2; slug `"007"` đọc lại thành `7` (mất số 0 đầu, định danh bị đổi), 2/2; sprint5 trả đúng chuỗi. Hãng tên số làm `GET /brands`, `/brands/search`, `/brands/{brandId}` vi phạm schema (chữ ký gộp).
- **Severity**: Low theo khung (dữ liệu bất thường), giữ Medium theo yếu tố điều chỉnh của C-16 vì bản ghi đọc lại sai (slug mất số 0 đầu); P2 vì client dựa vào kiểu dữ liệu của hợp đồng API.
- `repro.py` chọn ca đầu tiên JUnit nêu cho chữ ký `ST108 POST /brands`, là ca 409 slug trùng (09VLWO, `spec-drift` Q6), nên `repro-output.txt` chỉ tái hiện 1/2 (lần đầu tạo được hãng); tái hiện đúng bug bằng `repro-manual.txt`. Cột "Bản" của bug là "chỉ with-bugs"; dòng triage ghi "cả hai" cho chữ ký (ca 409 có ở cả hai bản).

### BUG-07: `PUT` không có thân trả 200

- **Bước**: `curl -sS -X PUT -H "Authorization: Bearer $TS_TOKEN" http://127.0.0.1:8091/brands/1`
- **Mong đợi**: 4xx (thiếu thân bắt buộc, AC-1, Q8). **Thực tế**: 200 `{"success":true}` (lần đầu), `{"success":false}` (lần sau); `PUT /products/{productId}` với thân byte rác trả 200 `{"success":false}`.

### BUG-08: xoá hãng, sản phẩm không cần token

- **Bước**: trên bản vừa seed, `curl -sS -X DELETE http://127.0.0.1:8091/brands/3` (không header `Authorization`) rồi `GET /brands/3`; tương tự `/products/26`. Lệnh và kết quả ở `evidence/bugs/BUG-08/repro-manual.txt`.
- **Mong đợi**: 401 (AC-5, đặc tả khai `security`). **Thực tế**: 204 và bản ghi mất (`GET` trả 404), 2/2 cho cả hãng và sản phẩm; hãng đang dùng trả 409 "used elsewhere" thay vì 401 (chữ ký `ST203`, `ST401`). Đối chiếu: with-bugs `DELETE /categories/12` không token trả 401; sprint5 `DELETE /brands/<id>` không token trả 401.
- **Severity**: Critical (mất dữ liệu không cần đăng nhập, công sức gần bằng 0); P1.

### BUG-09: tìm kiếm khớp mô tả

- **Bước**: `curl -sS 'http://127.0.0.1:8091/products/search?q=adju'` (ví dụ thu nhỏ của PR-6) và `q=steel`.
- **Mong đợi**: mọi kết quả chứa từ khoá trong tên (Q12; câu trả lời đã xác nhận 2026-12-25). **Thực tế**: `adju` trả 6 sản phẩm, 5 tên không chứa từ khoá (Bolt Cutters, Slip Joint Pliers, Mini Screwdriver, Circular Saw, Cordless Drill 20V); `steel` trả 18, không tên nào chứa "steel". sprint5: `adju` chỉ trả Adjustable Wrench.

### BUG-10: `is_rental=false` trả sản phẩm cho thuê

- **Bước**: `curl -sS 'http://127.0.0.1:8091/products?is_rental=false'`
- **Mong đợi**: chỉ sản phẩm không cho thuê (Q9). **Thực tế**: đúng 3 sản phẩm cho thuê (Excavator, Bulldozer, Crane, `is_rental` = 1); sprint5 trả 50 sản phẩm không cho thuê. Khách lọc "mua" nhận danh sách thuê: chức năng chính sai → High.

### BUG-11: lọc theo hãng lẫn sản phẩm cho thuê

- **Bước**: `curl -sS 'http://127.0.0.1:8091/products?by_brand=1&page=3'`
- **Mong đợi**: không có sản phẩm cho thuê (Q10). **Thực tế**: `total` 27 (danh sách mặc định 26 không có sản phẩm cho thuê), trang 3 có Excavator, Bulldozer, Crane; sprint5 không lẫn. Lọc trả sai dữ liệu khách nhìn thấy: High theo kế hoạch test mục 5.1; có cách khác nên P2.

## Lịch sử thay đổi

| Ngày | Thay đổi | Lý do |
|---|---|---|
| 2026-12-25 | Tạo 11 bug, severity và priority chốt ở HITL #3 (ủy quyền) | `triage.md` mục 4 |
| 2026-12-25 | Id ca theo lần chính thức `run-20261225T043259Z`; tiêu đề dạng `[Chức năng] hành vi sai`; BUG-03 mở rộng (mọi id không tồn tại, cả hai bản); BUG-05 cả hai bản; BUG-06 thêm biến thể slug, Medium; BUG-11 High | `reviews/review-defects.md` A-01, A-02, B-01, C-01, C-02, D-01, N-01; `reviews/review-executor.md` D-02 |
| 2026-12-25 | Ghi xác nhận của chủ đồ án: 11 bug cùng severity, priority; oracle Q12 của BUG-09 | Chủ đồ án xác nhận cổng HITL #1, #3 |
