# Triage của feature example

Phân loại mọi chữ ký Schemathesis của lần chạy FR-01 trên bản sprint5-with-bugs; `run_tests.py` đòi mỗi chữ ký có một dòng ở bảng dưới.

- **Lần chạy**: FR-01 (TC-004), seed 42, `-n` 50, 1 241 ca, 42 chữ ký; cột Bản theo `diff_versions.py`
- **Đơn vị**: chữ ký (mã ST, `METHOD /path`)
- **Số nhóm**: 9 bug, 3 câu hỏi đặc tả, dữ liệu test, nhiễu
- **Câu hỏi liên quan**: Q5 → Q8

## Chữ ký

| Chữ ký | Bản | Loại | Id ca | Lý do | Liên kết |
|---|---|---|---|---|---|
| `ST101 GET /products` | cả hai | real-bug | X0M6j7 | `?between=&sort=0` trả 500 (AC-1) | BUG-01 |
| `ST103 GET /products` | cả hai | duplicate | X0M6j7 | Cùng ca 500 của BUG-01 | `ST101 GET /products` |
| `ST101 GET /categories/search` | cả hai | real-bug | FIrPT0 | `?q=000(` trả 500 (AC-1) | BUG-02 |
| `ST103 GET /categories/search` | cả hai | duplicate | FIrPT0 | Cùng ca 500 của BUG-02 | `ST101 GET /categories/search` |
| `ST101 GET /products/{productId}/related` | không so được | real-bug | mHIS9K | Id quá lớn trả 500 thay vì 404 (AC-1) | BUG-03 |
| `ST103 GET /products/{productId}/related` | không so được | duplicate | mHIS9K | Cùng ca 500 của BUG-03 | `ST101 GET /products/{productId}/related` |
| `ST101 PUT /brands/{brandId}` | không so được | real-bug | Xm8za3 | Thân có khoá lạ trả 500 (AC-1) | BUG-04 |
| `ST103 PUT /brands/{brandId}` | không so được | duplicate | Xm8za3 | Cùng ca 500 của BUG-04 | `ST101 PUT /brands/{brandId}` |
| `ST101 PUT /categories/{categoryId}` | không so được | real-bug | Q2ahgl | Thân `{"": null}` trả 500 (AC-1) | BUG-05 |
| `ST103 PUT /categories/{categoryId}` | không so được | duplicate | Q2ahgl | Cùng ca 500 của BUG-05 | `ST101 PUT /categories/{categoryId}` |
| `ST101 PUT /products/{productId}` | không so được | real-bug | 2IM5yf | Thân có khoá lạ trả 500 (AC-1) | BUG-06 |
| `ST103 PUT /products/{productId}` | không so được | duplicate | 2IM5yf | Cùng ca 500 của BUG-06 | `ST101 PUT /products/{productId}` |
| `ST101 Stateful tests` | không so được | real-bug | shzWOV | `GET /brands/search` với `q` có ký tự ngoài ASCII trả 500 (AC-1) | BUG-07 |
| `ST103 Stateful tests` | không so được | duplicate | shzWOV | Cùng ca 500 của BUG-07 | `ST101 Stateful tests` |
| `ST108 GET /brands` | chỉ with-bugs | real-bug | yPapgO | Tên brand trả về kiểu số (`0`) sau khi tạo brand tên `"0"`, đặc tả khai chuỗi | BUG-08 |
| `ST108 GET /brands/search` | chỉ with-bugs | duplicate | PssTk6 | Cùng nguyên nhân BUG-08 | `ST108 GET /brands` |
| `ST108 GET /brands/{brandId}` | chỉ with-bugs | duplicate | MIF2GF | Cùng nguyên nhân BUG-08 | `ST108 GET /brands` |
| `ST108 POST /brands` | cả hai | spec-drift | OQeD9p | 409 slug trùng khớp nhiều nhánh `oneOf`; ca `oiKSsg` (tên `"0"` trả số) cùng nguyên nhân BUG-08 | Q6 |
| `ST108 POST /categories` | cả hai | spec-drift | JtlPl9 | 409 slug trùng khớp nhiều nhánh `oneOf` | Q6 |
| `ST108 GET /products` | cả hai | spec-drift | xxsvYL | Trường số nguyên trả `null` | Q7 |
| `ST108 GET /products/search` | cả hai | spec-drift | FBeuKs | Trường số nguyên trả `null` | Q7 |
| `ST201 GET /brands/search` | cả hai | spec-drift | XUmKoW | Thiếu `q` bắt buộc vẫn trả 200 | Q8 |
| `ST201 GET /categories/search` | cả hai | spec-drift | m1cbv5 | Thiếu `q` bắt buộc vẫn trả 200 | Q8 |
| `ST201 GET /products/search` | cả hai | spec-drift | bKbDXG | Thiếu `q` bắt buộc vẫn trả 200 | Q8 |
| `ST201 GET /products` | cả hai | spec-drift | xxsvYL | `by_category=null` sai kiểu vẫn trả 200 | Q8 |
| `ST201 PUT /brands/{brandId}` | không so được | spec-drift | 5j6RnK | Không thân (thiếu trường bắt buộc) vẫn trả 200 | Q8 |
| `ST201 PUT /categories/{categoryId}` | không so được | spec-drift | cPE6ox | Không thân vẫn trả 200 | Q8 |
| `ST201 PUT /products/{productId}` | không so được | spec-drift | VlHlRc | Thân không phải JSON vẫn trả 200 | Q8 |
| `ST202 POST /brands` | cả hai | spec-drift | ezC6vL | `{}` hợp lệ theo đặc tả (không trường bắt buộc) bị 422 | Q8 |
| `ST202 POST /categories` | cả hai | spec-drift | aSW6qw | `{}` hợp lệ theo đặc tả bị 422 | Q8 |
| `ST202 PUT /brands/{brandId}` | không so được | spec-drift | CjDfT2 | Thân có khoá lạ hợp lệ theo đặc tả bị 422 | Q8 |
| `ST202 POST /products` | không so được | test-issue | AWFVVb | 422 vì id tham chiếu (brand, category, ảnh) do fuzz sinh không có | – |
| `ST202 PUT /products/{productId}` | không so được | test-issue | WWr2VT | 422 vì id tham chiếu không có | – |
| `ST202 DELETE /brands/{brandId}` | không so được | test-issue | cp0B90 | 422 "brand is used elsewhere": brand còn sản phẩm trong dữ liệu seed | – |
| `ST202 DELETE /categories/{categoryId}` | không so được | test-issue | TVMFOm | Id vượt miền số nguyên trả 422 | – |
| `ST202 DELETE /products/{productId}` | không so được | test-issue | hPpJJn | 422: sản phẩm còn liên kết trong dữ liệu seed | – |
| `ST203 DELETE /brands/{brandId}` | không so được | real-bug | l2zrzx | Không có header `Authorization` trả 409 thay vì 401 (AC-5) | BUG-09 |
| `ST203 DELETE /products/{productId}` | không so được | duplicate | JbE3Mr | Cùng nguyên nhân BUG-09 | `ST203 DELETE /brands/{brandId}` |
| `ST401 DELETE /brands/{brandId}` | không so được | duplicate | cvx8Aj | Bỏ qua xác thực, cùng nguyên nhân BUG-09 | `ST203 DELETE /brands/{brandId}` |
| `ST401 DELETE /products/{productId}` | không so được | duplicate | bgZhw7 | Bỏ qua xác thực, cùng nguyên nhân BUG-09 | `ST203 DELETE /brands/{brandId}` |
| `ST204 *` | cả hai | noise | – | `TRACE` trả 405 không có header `Allow`; requirement không đòi | Q5 |

## Ghi chú

- Operation của sprint5 không có ca được nhận (id ULID) ghi "không so được": thiếu đối chiếu, không phải bằng chứng lỗi cài sẵn.
- Ca `oiKSsg` (tạo brand tên `"0"`) giải thích BUG-08: dữ liệu do fuzz tạo làm lộ lỗi kiểu của các operation đọc.
- Id ca là id của lần chạy được triage: Schemathesis sinh id mới mỗi lần chạy (chữ ký thì tất định); `repro.py` tìm bug theo chữ ký trong JUnit của lần chạy đã công bố.
- `Stateful tests` là operation giả của pha stateful; `ST202 POST /products` thuộc operation khảo sát (`fuzz-plan.md` mục 1), dòng của nó giữ lại để đối chiếu.
