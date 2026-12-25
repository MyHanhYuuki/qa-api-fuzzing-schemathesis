# Triage: toolshop-catalog-cart

Phân loại phát hiện của các lần chạy feature `toolshop-catalog-cart`: chữ ký Schemathesis của bản with-bugs (vai `triage`), thuộc tính, đối chứng âm.

- **Lần chạy gần nhất**: nháp `run-20261225T034205Z`, `failed`, mã 1 (41 chữ ký chưa triage, ba thuộc tính đỏ trên with-bugs)
- **Cấu hình**: seed 42, `-n` 50, bốn pha, `--checks all`; ảnh Schemathesis 4.36.5 `sha256:99257264…39ba4`; SHA-256 đặc tả ở `sut/sources.json`

## 1. Lần chạy

| Lần chạy | Loại (nháp / chính thức) | Bản | Kết cục | Operation chọn / thử | Số ca | Chữ ký | Chữ ký mới so với nháp |
|---|---|---|---|---|---|---|---|
| run-20261225T034205Z | nháp | with-bugs | failed (chưa có triage; PR-6, PR-7a, PR-7b đỏ) | 20 / 20 | 1 241 | 42 (41 trong phạm vi triage, 1 khảo sát) | — |
| run-20261225T034205Z | nháp | sprint5 | passed (vai `reference`) | 25 / 25 | xem hồ sơ | 38 | — |

## 2. Chữ ký

Id ca là của lần nháp trên (đổi mỗi lần chạy; `repro.py` tìm theo chữ ký ở lần chính thức đã công bố). Cột "Bản" theo `diff_versions.py` sau lần chính thức.

| Chữ ký | Bản | Loại | Id ca | Lý do | Liên kết |
|---|---|---|---|---|---|
| `ST101 GET /products` | with-bugs | real-bug | 8Pmyzq | `between=&sort=0` trả 500; Q15: tham số lọc rỗng phải bị từ chối 4xx hay bỏ qua, 5xx là lỗi (AC-1) | BUG-01 |
| `ST103 GET /products` | with-bugs | duplicate | 8Pmyzq | Cùng ca 500 của ST101, mã 500 không khai ở đặc tả | `ST101 GET /products` |
| `ST101 GET /categories/search` | with-bugs | real-bug | pwWvwc | `q=000(` trả 500; tìm kiếm với ký tự đặc biệt phải trả kết quả hay 4xx (AC-1) | BUG-02 |
| `ST103 GET /categories/search` | with-bugs | duplicate | pwWvwc | Cùng ca 500 | `ST101 GET /categories/search` |
| `ST101 Stateful tests` | with-bugs | real-bug | QFSfi7 | Chuỗi stateful kết thúc ở `GET /brands/search?q=<chuỗi Unicode có @>` trả 500 (AC-1) | BUG-05 |
| `ST103 Stateful tests` | with-bugs | duplicate | QFSfi7 | Cùng ca 500 | `ST101 Stateful tests` |
| `ST101 GET /products/{productId}/related` | with-bugs | real-bug | gsXFvD | Id số nguyên vượt cỡ (`2537205948779683905536`) trả 500 trang HTML thay vì 404 (AC-1) | BUG-03 |
| `ST103 GET /products/{productId}/related` | with-bugs | duplicate | gsXFvD | Cùng ca 500 | `ST101 GET /products/{productId}/related` |
| `ST101 PUT /brands/{brandId}` | with-bugs | real-bug | DXBwpB | Thân JSON có khoá lạ (khoá rỗng, Unicode) trả 500 thay vì 4xx hay bỏ qua khoá lạ (AC-1) | BUG-04 |
| `ST103 PUT /brands/{brandId}` | with-bugs | duplicate | DXBwpB | Cùng ca 500 | `ST101 PUT /brands/{brandId}` |
| `ST101 PUT /categories/{categoryId}` | with-bugs | duplicate | NYsVTX | Thân `{"": null}` trả 500: cùng dấu hiệu khoá lạ của BUG-04 ở operation sửa loại | `ST101 PUT /brands/{brandId}` |
| `ST103 PUT /categories/{categoryId}` | with-bugs | duplicate | NYsVTX | Cùng ca 500 | `ST101 PUT /brands/{brandId}` |
| `ST101 PUT /products/{productId}` | with-bugs | duplicate | zMN2PE | Thân có khoá lạ trả 500: cùng dấu hiệu của BUG-04 ở operation sửa sản phẩm | `ST101 PUT /brands/{brandId}` |
| `ST103 PUT /products/{productId}` | with-bugs | duplicate | zMN2PE | Cùng ca 500 | `ST101 PUT /brands/{brandId}` |
| `ST108 POST /brands` | with-bugs | real-bug | syFhby | API nhận `name` là số (`0`), lưu và trả `name` kiểu số trong phản hồi 201; tên hãng là chuỗi (AC-1, Q7: trường của AC sai kiểu là lỗi). Cùng operation còn ca 409 slug trùng khớp nhiều nhánh `oneOf` (1IRiTp, `spec-drift` theo Q6) | BUG-06 |
| `ST108 GET /brands` | with-bugs | duplicate | yUAdeZ | Hãng tên số do BUG-06 tạo ra được trả `name: 0` | `ST108 POST /brands` |
| `ST108 GET /brands/search` | with-bugs | duplicate | kPHP4c | Như trên, qua tìm kiếm hãng | `ST108 POST /brands` |
| `ST108 GET /brands/{brandId}` | with-bugs | duplicate | aM5jS1 | Như trên, qua đọc một hãng | `ST108 POST /brands` |
| `ST108 POST /categories` | with-bugs | spec-drift | LMGvLr | 409 slug trùng là đúng nghiệp vụ; thân khớp nhiều nhánh `oneOf` là lỗi viết đặc tả | Q6 |
| `ST108 GET /products` | with-bugs | spec-drift | xIe24m | `to` = `null` khi trang không có dữ liệu; đặc tả khai `integer`; trường phân trang không thuộc AC, `null` có nghĩa | Q7 |
| `ST108 GET /products/search` | with-bugs | spec-drift | OFhEmg | Như trên ở tìm kiếm | Q7 |
| `ST201 GET /products` | with-bugs | noise | xIe24m | `by_category=null&by_category=null` (sai kiểu) được nhận 200; Q15 chấp nhận bỏ qua tham số lọc sai dạng | Quyết định HITL #3 |
| `ST201 GET /brands/search` | with-bugs | spec-drift | 26GQGi | Thiếu `q` (đặc tả khai bắt buộc) trả toàn bộ danh sách; kết quả hợp lý nên đặc tả khai thừa | Q8 |
| `ST201 GET /categories/search` | with-bugs | spec-drift | 8T85uH | Như trên | Q8 |
| `ST201 GET /products/search` | with-bugs | spec-drift | amfNCg | Như trên | Q8 |
| `ST201 PUT /brands/{brandId}` | with-bugs | real-bug | WKWFo1 | `PUT` không có thân trả 200 `{"success":true}`; request thiếu thân phải bị từ chối 4xx (AC-1, Q8) | BUG-07 |
| `ST201 PUT /categories/{categoryId}` | with-bugs | duplicate | uAUvYM | `PUT` không thân trả 200: cùng dấu hiệu của BUG-07 | `ST201 PUT /brands/{brandId}` |
| `ST201 PUT /products/{productId}` | with-bugs | duplicate | v0Zp2t | Thân là byte rác trả 200 `{"success":false}` thay vì 4xx: cùng nhóm không kiểm thân của BUG-07 | `ST201 PUT /brands/{brandId}` |
| `ST202 POST /brands` | with-bugs | spec-drift | rsp4nS | `{}` bị 422 vì thiếu `name`, `slug`: đặc tả không khai trường bắt buộc, yêu cầu của API hợp lý | Q8 |
| `ST202 POST /categories` | with-bugs | spec-drift | BZjwFa | Như trên | Q8 |
| `ST202 PUT /brands/{brandId}` | with-bugs | spec-drift | Kec72f | Thân có `name` không phải chuỗi bị 422; đặc tả không ràng buộc như API | Q8 |
| `ST202 PUT /products/{productId}` | with-bugs | spec-drift | 4gP1jS | Như trên với `name`, `description` | Q8 |
| `ST202 DELETE /brands/{brandId}` | with-bugs | noise | Bm3DOj | Xoá id không còn tồn tại (đã bị chính lần chạy xoá) trả 422 "selected id is invalid"; đặc tả khai 422, requirement không đòi 404 riêng | Quyết định HITL #3 |
| `ST202 DELETE /categories/{categoryId}` | with-bugs | noise | eKmN65 | Id vượt cỡ trả 422; như trên | Quyết định HITL #3 |
| `ST202 DELETE /products/{productId}` | with-bugs | noise | ewhRWc | Như trên | Quyết định HITL #3 |
| `ST203 DELETE /brands/{brandId}` | with-bugs | real-bug | bJc6Hd | `DELETE` không có header `Authorization` trả 409 "brand is used elsewhere": request không token đi vào kiểm nghiệp vụ thay vì 401 (AC-5) | BUG-08 |
| `ST203 DELETE /products/{productId}` | with-bugs | duplicate | Vgg3Ej | Như trên ở sản phẩm (409 "product is used elsewhere") | `ST203 DELETE /brands/{brandId}` |
| `ST401 DELETE /brands/{brandId}` | with-bugs | duplicate | GOBtNb | Không token trả 422 (id đã bị xoá bởi lần có token ngay trước) thay vì 401: cùng nguyên nhân thiếu kiểm xác thực của BUG-08 | `ST203 DELETE /brands/{brandId}` |
| `ST401 DELETE /products/{productId}` | with-bugs | duplicate | xFObgI | Như trên | `ST203 DELETE /brands/{brandId}` |
| `ST204 *` | with-bugs | noise | 93aDPb, n4vESx | `TRACE` trả 405 không có header `Allow` (`TRACE /categories/tree`, `TRACE /products/{productId}/related`); requirement không đòi `Allow` (Q5) | Quyết định HITL #3 |

- Ngoài phạm vi triage: `ST202 POST /products` (operation khảo sát; id hãng, loại, ảnh do fuzz sinh không tồn tại).

## 3. Thuộc tính và đối chứng âm

| Mã | Bản | Kết quả | Ví dụ thu nhỏ / tập chữ ký | Ghi chú |
|---|---|---|---|---|
| PR-1 | with-bugs, sprint5 | xanh, xanh | | test chặn dữ liệu rỗng xanh |
| PR-2 | with-bugs, sprint5 | xanh, xanh | | |
| PR-3 | with-bugs, sprint5 | xanh, xanh | | |
| PR-6 | with-bugs | đỏ | từ khoá `adju`: kết quả có Bolt Cutters, Circular Saw, Cordless Drill 20V, Mini Screwdriver, Slip Joint Pliers (tên không chứa từ khoá) | ứng viên BUG-09; sprint5 xanh |
| PR-7a | with-bugs | đỏ | `is_rental=false`: Excavator, Bulldozer, Crane (`is_rental` = 1) | ứng viên BUG-10; sprint5 xanh |
| PR-7b | with-bugs | đỏ | `by_brand` = hãng thứ nhất, trang 3: Excavator, Bulldozer, Crane (cho thuê) | ứng viên BUG-11; sprint5 xanh |
| PR-5 | sprint5 | xanh | | |
| NC-1 | with-bugs | đỏ đúng chỗ | `{ST108 GET /products/{productId}}` | |
| NC-2 | with-bugs | đỏ đúng chỗ | `{ST101 GET /brands/{brandId}}` | |
| NC-3 | with-bugs | đỏ đúng chỗ | `brand=None, page=1` | |
| NC-4 | sprint5 | đỏ đúng chỗ | add → add cùng sản phẩm | |

## 4. Quyết định HITL #3

| Chữ ký hay mã | Quyết định | Severity | Người quyết, ngày |
|---|---|---|---|

## 5. Sửa testware

| Ngày | TC | Nguyên nhân | Thay đổi | Lần nháp xác nhận |
|---|---|---|---|---|
| 2026-12-25 | — | Không có `test-issue` ở lần nháp | — | run-20261225T034205Z |
