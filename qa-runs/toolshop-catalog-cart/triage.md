# Triage: toolshop-catalog-cart

Phân loại phát hiện của các lần chạy feature `toolshop-catalog-cart`: chữ ký Schemathesis của bản with-bugs (vai `triage`), thuộc tính, đối chứng âm.

- **Lần chạy gần nhất**: chính thức `run-20261225T043259Z` (commit `be2c3d0`), `failed`, mã 1: 41 chữ ký đều có dòng triage, không chữ ký mới; ba thuộc tính đỏ trên with-bugs là bug đã duyệt (BUG-09 → BUG-11)
- **Cấu hình**: seed 42, `-n` 50, bốn pha, `--checks all`; ảnh Schemathesis 4.36.5 `sha256:99257264…39ba4`; SHA-256 đặc tả ở `sut/sources.json`

## 1. Lần chạy

| Lần chạy | Loại (nháp / chính thức) | Bản | Kết cục | Operation chọn / thử | Số ca | Chữ ký | Chữ ký mới so với nháp |
|---|---|---|---|---|---|---|---|
| run-20261225T034205Z | nháp | with-bugs | failed (chưa có triage; PR-6, PR-7a, PR-7b đỏ) | 20 / 20 | 1 241 | 42 (41 trong phạm vi triage, 1 khảo sát) | — |
| run-20261225T034205Z | nháp | sprint5 | passed (vai `reference`) | 25 / 25 | 1 425 | 38 | — |
| run-20261225T035056Z | nháp (`--part=fuzz`) | with-bugs | passed | 20 / 20 | 1 241 | 41 + 1 khảo sát | 0 |
| run-20261225T035506Z | chính thức, rút lại (không công bố) | cả hai | failed (cùng kết quả với lần dưới) | 20 / 20; 25 / 25 | 1 241; 1 425 | 41 + 1; 38 | 0 |
| run-20261225T041210Z | nháp sau lần rút lại | cả hai | failed (PR đỏ như trên); `compare_draft.py` khớp 31 test, 79 chữ ký | 20 / 20; 25 / 25 | 1 241; 1 425 | 41 + 1; 38 | 0 |
| run-20261225T043259Z | chính thức | with-bugs | failed (PR-6, PR-7a, PR-7b đỏ; fuzz `passed`) | 20 / 20 | 1 241 | 41 + 1 khảo sát | 0 |
| run-20261225T043259Z | chính thức | sprint5 | passed | 25 / 25 | 1 425 | 38 | — |
| run-20261225T044409Z | nháp sau lần chính thức | cả hai | failed (PR đỏ như lần chính thức); `compare_draft.py` khớp 31 test, 79 chữ ký | 20 / 20; 25 / 25 | 1 241; 1 425 | 41 + 1; 38 | 0 |

- Lần chính thức `run-20261225T035506Z` bị rút lại: hồ sơ của nó mang đường dẫn tuyệt đối của máy chạy (khối "Explanation:" của Hypothesis trong ví dụ thu nhỏ NC-3; review bước 4 D-01). Sửa testware ở commit `be2c3d0` (mục 5) và chạy lần chính thức mới; hồ sơ cũ giữ ngoài repo, không vào RTM.

## 2. Chữ ký

Id ca là của lần chính thức `run-20261225T043259Z` (tra được ở `schemathesis-report/toolshop-catalog-cart/with-bugs/junit.xml`; id đổi mỗi lần chạy, `repro.py` tìm theo chữ ký). Cột "Bản" theo `diff_versions.py` với operation chung; `Stateful tests` và `ST204 *` (không phải operation chung) ghi theo hồ sơ sprint5 và lệnh `curl` gọi lại trên sprint5.

| Chữ ký | Bản | Loại | Id ca | Lý do | Liên kết |
|---|---|---|---|---|---|
| `ST101 GET /products` | cả hai | real-bug | EsoEEj | `between=&sort=0` trả 500; Q15: tham số lọc rỗng phải bị từ chối 4xx hay bỏ qua, 5xx là lỗi (AC-1) | BUG-01 |
| `ST103 GET /products` | cả hai | duplicate | EsoEEj | Cùng ca 500 của ST101, mã 500 không khai ở đặc tả | `ST101 GET /products` |
| `ST101 GET /categories/search` | cả hai | real-bug | UnV2Xw | `q=000(` trả 500; tìm kiếm với ký tự đặc biệt phải trả kết quả hay 4xx (AC-1) | BUG-02 |
| `ST103 GET /categories/search` | cả hai | duplicate | UnV2Xw | Cùng ca 500 | `ST101 GET /categories/search` |
| `ST101 Stateful tests` | cả hai | real-bug | lvwqop | Chuỗi stateful kết thúc ở `GET /brands/search?q=<chuỗi Unicode có @>` trả 500 (AC-1) | BUG-05 |
| `ST103 Stateful tests` | with-bugs | duplicate | lvwqop | Cùng ca 500 | `ST101 Stateful tests` |
| `ST101 GET /products/{productId}/related` | không so được | real-bug | zsUuZi | Id số nguyên vượt cỡ (`2537205948779683905536`) trả 500 trang HTML thay vì 404 (AC-1) | BUG-03 |
| `ST103 GET /products/{productId}/related` | không so được | duplicate | zsUuZi | Cùng ca 500 | `ST101 GET /products/{productId}/related` |
| `ST101 PUT /brands/{brandId}` | không so được | real-bug | b7RKwx | Thân JSON có khoá lạ (khoá rỗng, Unicode) trả 500 thay vì 4xx hay bỏ qua khoá lạ (AC-1) | BUG-04 |
| `ST103 PUT /brands/{brandId}` | không so được | duplicate | b7RKwx | Cùng ca 500 | `ST101 PUT /brands/{brandId}` |
| `ST101 PUT /categories/{categoryId}` | không so được | duplicate | vsKOa8 | Thân `{"": null}` trả 500: cùng dấu hiệu khoá lạ của BUG-04 ở operation sửa loại | `ST101 PUT /brands/{brandId}` |
| `ST103 PUT /categories/{categoryId}` | không so được | duplicate | vsKOa8 | Cùng ca 500 | `ST101 PUT /brands/{brandId}` |
| `ST101 PUT /products/{productId}` | không so được | duplicate | HSlq2n | Thân có khoá lạ trả 500: cùng dấu hiệu của BUG-04 ở operation sửa sản phẩm | `ST101 PUT /brands/{brandId}` |
| `ST103 PUT /products/{productId}` | không so được | duplicate | HSlq2n | Cùng ca 500 | `ST101 PUT /brands/{brandId}` |
| `ST108 POST /brands` | cả hai | real-bug | Rq7y7A (201), 09VLWO (409) | Request gửi chuỗi `"name": "0"`, phản hồi 201 trả `"name": 0` kiểu số (chuỗi số bị đổi thành số, cả `slug`); tên hãng là chuỗi (AC-1, Q7: trường của AC sai kiểu là lỗi). Cùng chữ ký còn ca 409 slug trùng khớp nhiều nhánh `oneOf` (`spec-drift` theo Q6); cột "Bản" "cả hai" là của chữ ký (ca 409), bug của ca 201 chỉ có ở with-bugs | BUG-06 |
| `ST108 GET /brands` | chỉ with-bugs | duplicate | LxZ2u1 | Hãng tên số do BUG-06 tạo ra được trả `name: 0` | `ST108 POST /brands` |
| `ST108 GET /brands/search` | chỉ with-bugs | duplicate | FRqqDz | Như trên, qua tìm kiếm hãng | `ST108 POST /brands` |
| `ST108 GET /brands/{brandId}` | chỉ with-bugs | duplicate | h5ksJn | Như trên, qua đọc một hãng | `ST108 POST /brands` |
| `ST108 POST /categories` | cả hai | spec-drift | Kxpavt | 409 slug trùng là đúng nghiệp vụ; thân khớp nhiều nhánh `oneOf` là lỗi viết đặc tả | Q6 |
| `ST108 GET /products` | cả hai | spec-drift | KBHfcD | `to` = `null` khi trang không có dữ liệu; đặc tả khai `integer`; trường phân trang không thuộc AC, `null` có nghĩa | Q7 |
| `ST108 GET /products/search` | cả hai | spec-drift | Q4r4u8 | Như trên ở tìm kiếm | Q7 |
| `ST201 GET /products` | cả hai | noise | KBHfcD | `by_category=null&by_category=null` (sai kiểu) được nhận 200; Q15 chấp nhận bỏ qua tham số lọc sai dạng | Quyết định HITL #3 |
| `ST201 GET /brands/search` | cả hai | spec-drift | OTPsNu | Thiếu `q` (đặc tả khai bắt buộc) trả toàn bộ danh sách; kết quả hợp lý nên đặc tả khai thừa | Q8 |
| `ST201 GET /categories/search` | cả hai | spec-drift | 6vBWbS | Như trên | Q8 |
| `ST201 GET /products/search` | cả hai | spec-drift | UL8dDM | Như trên | Q8 |
| `ST201 PUT /brands/{brandId}` | không so được | real-bug | 0WNNqf | `PUT` không có thân trả 200 `{"success":true}`; request thiếu thân phải bị từ chối 4xx (AC-1, Q8) | BUG-07 |
| `ST201 PUT /categories/{categoryId}` | không so được | duplicate | nHdRg4 | `PUT` không thân trả 200: cùng dấu hiệu của BUG-07 | `ST201 PUT /brands/{brandId}` |
| `ST201 PUT /products/{productId}` | không so được | duplicate | TezzMS | Thân là byte rác trả 200 `{"success":false}` thay vì 4xx: cùng nhóm không kiểm thân của BUG-07 | `ST201 PUT /brands/{brandId}` |
| `ST202 POST /brands` | cả hai | spec-drift | 4aQmdP | `{}` bị 422 vì thiếu `name`, `slug`: đặc tả không khai trường bắt buộc, yêu cầu của API hợp lý | Q8 |
| `ST202 POST /categories` | cả hai | spec-drift | Z61nzP | Như trên | Q8 |
| `ST202 PUT /brands/{brandId}` | không so được | spec-drift | JKU71P | Thân có `name` không phải chuỗi bị 422; đặc tả không ràng buộc như API | Q8 |
| `ST202 PUT /products/{productId}` | không so được | spec-drift | qDr7zp | Như trên với `name`, `description` | Q8 |
| `ST202 DELETE /brands/{brandId}` | không so được | noise | z9vb3I | Xoá id không còn tồn tại (đã bị chính lần chạy xoá) trả 422 "selected id is invalid"; đặc tả khai 422, requirement không đòi 404 riêng | Quyết định HITL #3 |
| `ST202 DELETE /categories/{categoryId}` | không so được | noise | Ai0FTh | Id vượt cỡ trả 422; như trên | Quyết định HITL #3 |
| `ST202 DELETE /products/{productId}` | không so được | noise | jDd3f3 | Như trên | Quyết định HITL #3 |
| `ST203 DELETE /brands/{brandId}` | không so được | real-bug | AmIwLm | `DELETE` không có header `Authorization` trả 409 "brand is used elsewhere": request không token đi vào kiểm nghiệp vụ thay vì 401 (AC-5) | BUG-08 |
| `ST203 DELETE /products/{productId}` | không so được | duplicate | kujUtk | Như trên ở sản phẩm (409 "product is used elsewhere") | `ST203 DELETE /brands/{brandId}` |
| `ST401 DELETE /brands/{brandId}` | không so được | duplicate | 5oBOxc | Không token trả 422 (id đã bị xoá bởi lần có token ngay trước) thay vì 401: cùng nguyên nhân thiếu kiểm xác thực của BUG-08 | `ST203 DELETE /brands/{brandId}` |
| `ST401 DELETE /products/{productId}` | không so được | duplicate | a4JXAz | Như trên | `ST203 DELETE /brands/{brandId}` |
| `ST204 *` | cả hai | noise | I3XVa0, IiAAk1 | `TRACE` trả 405 không có header `Allow` (`TRACE /categories/tree`, `TRACE /products/{productId}/related`); requirement không đòi `Allow` (Q5) | Quyết định HITL #3 |

- Ngoài phạm vi triage: `ST202 POST /products` (operation khảo sát; id hãng, loại, ảnh do fuzz sinh không tồn tại).

## 3. Thuộc tính và đối chứng âm

| Mã | Bản | Kết quả | Ví dụ thu nhỏ / tập chữ ký | Ghi chú |
|---|---|---|---|---|
| PR-1 | with-bugs, sprint5 | xanh, xanh | | test chặn dữ liệu rỗng xanh |
| PR-2 | with-bugs, sprint5 | xanh, xanh | | |
| PR-3 | with-bugs, sprint5 | xanh, xanh | | |
| PR-6 | with-bugs | đỏ | từ khoá `adju`: kết quả có Bolt Cutters, Circular Saw, Cordless Drill 20V, Mini Screwdriver, Slip Joint Pliers (tên không chứa từ khoá) | BUG-09; sprint5 xanh |
| PR-7a | with-bugs | đỏ | `is_rental=false`: Excavator, Bulldozer, Crane (`is_rental` = 1) | BUG-10; sprint5 xanh |
| PR-7b | with-bugs | đỏ | `by_brand` = hãng thứ nhất, trang 3: Excavator, Bulldozer, Crane (cho thuê) | BUG-11; sprint5 xanh |
| PR-5 | sprint5 | xanh | | |
| NC-1 | with-bugs | đỏ đúng chỗ | `{ST108 GET /products/{productId}}` | |
| NC-2 | with-bugs | đỏ đúng chỗ | `{ST101 GET /brands/{brandId}}` | |
| NC-3 | with-bugs | đỏ đúng chỗ | `brand=None, page=1` | |
| NC-4 | sprint5 | đỏ đúng chỗ | add → add cùng sản phẩm | |

## 4. Quyết định HITL #3

| Chữ ký hay mã | Quyết định | Severity | Người quyết, ngày |
|---|---|---|---|
| `ST203 DELETE /brands/{brandId}` (+ `ST203 DELETE /products/{productId}`, `ST401` ×2) | Bug BUG-08: xoá không token thành công (204), tái hiện 2/2; P1 | Critical | orchestrator (ủy quyền HITL #3), 2026-12-25 |
| PR-7a | Bug BUG-10: oracle Q9; sprint5 xanh nên oracle thoả được; lọc sai, có cách khác (danh sách mặc định) nên P2 | High | orchestrator, 2026-12-25 |
| PR-6 | Bug BUG-09: oracle Q12 (đã xác nhận 2026-12-25); tìm kiếm trả thừa là Medium theo kế hoạch test mục 5.1; P2 | Medium | orchestrator, 2026-12-25 |
| PR-7b | Bug BUG-11: oracle Q10; lọc trả sai dữ liệu khách nhìn thấy là High theo kế hoạch test mục 5.1; có cách khác (lọc thêm `is_rental`) nên P2 | High | orchestrator, 2026-12-25 |
| `ST101 GET /categories/search` | Bug BUG-02 (cả hai bản); P2 | Medium | orchestrator (ủy quyền HITL #3), 2026-12-25 |
| `ST101 Stateful tests` | Bug BUG-05 (cả hai bản); P2 | Medium | orchestrator (ủy quyền HITL #3), 2026-12-25 |
| `ST101 GET /products/{productId}/related` | Bug BUG-03 (cả hai bản, mọi id không tồn tại): nâng một bậc vì trang lỗi debug lộ stack trace; P2 | Medium | orchestrator (ủy quyền HITL #3), 2026-12-25 |
| `ST101 GET /products` | Bug BUG-01 (cả hai bản): hạ một bậc, chỉ gặp khi sửa URL bằng tay (C-16); P3 | Low | orchestrator (ủy quyền HITL #3), 2026-12-25 |
| `ST101 PUT /brands/{brandId}` (+ PUT loại, sản phẩm) | Bug BUG-04: request do quản trị tự dựng; P3 | Low | orchestrator, 2026-12-25 |
| `ST108 POST /brands` (+ ba `GET` của hãng) | Bug BUG-06: chuỗi số trả về kiểu số (`"0"` → `0`, slug `"007"` → `7`), tái hiện thủ công 2/2; theo khung là Low (dữ liệu bất thường) nhưng bản ghi đọc lại sai (mất số 0 đầu của slug) nên giữ bậc theo yếu tố điều chỉnh của C-16; P2 vì client dựa vào kiểu | Medium | orchestrator, 2026-12-25 |
| `ST201 PUT /brands/{brandId}` (+ PUT loại, sản phẩm) | Bug BUG-07; P3 | Low | orchestrator, 2026-12-25 |
| `ST108 POST /categories`, `ST108 GET /products`, `ST108 GET /products/search`, ba `ST201 GET …/search`, bốn `ST202` của `POST`, `PUT` | `spec-drift` theo Q6, Q7, Q8: hành vi đúng nghiệp vụ, đặc tả cần sửa; không là bug, ghi mở ở báo cáo | — | orchestrator, 2026-12-25 |
| `ST204 *` | `noise` (Q5): không đòi `Allow`; không tắt check | — | orchestrator (ủy quyền HITL #3), 2026-12-25 |
| `ST201 GET /products` | `noise` (Q15): bỏ qua tham số lọc sai kiểu được chấp nhận | — | orchestrator (ủy quyền HITL #3), 2026-12-25 |
| `ST202 DELETE /brands/{brandId}`, `/categories/{categoryId}`, `/products/{productId}` | `noise`: 422 cho id không còn tồn tại hay vượt cỡ, đặc tả khai 422, requirement không đòi 404 riêng | — | orchestrator, 2026-12-25 |

## 5. Sửa testware

| Ngày | TC | Nguyên nhân | Thay đổi | Lần nháp xác nhận |
|---|---|---|---|---|
| 2026-12-25 | — | Không có `test-issue` ở lần nháp | — | run-20261225T034205Z |
| 2026-12-25 | TC-006 → TC-009 (NC) | Hồ sơ lần chính thức chứa đường dẫn máy từ khối "Explanation:" của Hypothesis (riêng tư) | `falsifying()` của `test_nc.py` dừng ở dòng `Explanation:` (commit `be2c3d0`) | lần chính thức run-20261225T043259Z; nháp sau đó so khớp |
