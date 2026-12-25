# Soát đặc tả của feature toolshop-catalog-cart

Kết quả đọc đặc tả OpenAPI hai bản và khám phá chỉ đọc (`GET`) trên hai bản vừa seed: operation trong phạm vi, schema, `security` và hành vi quan sát `O-xx`.

- **Đặc tả**: `sut/downloads/specs/with-bugs.json` (OpenAPI 3.0.0, 57 operation), `sut/downloads/specs/sprint5.json` (OpenAPI 3.2.0, 88 operation theo Schemathesis); SHA-256 ở `sut/sources.json`
- **Khám phá**: 2026-12-25, khoảng 170 request `GET` qua `scripts/check_target.py` tới `127.0.0.1:8091`, `127.0.0.1:8092`; không `POST`, `PUT`, `DELETE`, không chạy Schemathesis (FZ-01)
- **Người viết**: test-design (orchestrator chạy bước 1)

## 1. Operation trong phạm vi

| Nhóm | with-bugs | sprint5 | Ghi chú |
|---|---|---|---|
| products | 7: `GET/POST /products`, `GET/PUT/DELETE /products/{productId}`, `GET /products/{productId}/related`, `GET /products/search` | cùng 7, id chuỗi ULID | sprint5 có thêm `PATCH`, `QUERY`, `/specs`: ngoài phạm vi |
| brands | 6: `GET/POST /brands`, `GET/PUT/DELETE /brands/{brandId}`, `GET /brands/search` | cùng 6 | |
| categories | 7: `GET /categories/tree`, `GET/POST /categories`, `GET/PUT/DELETE /categories/{categoryId}`, `GET /categories/search` | 6: không có `GET /categories/{categoryId}` | giao hai bản = 19 operation |
| categories (chỉ sprint5) | không có | `GET /categories/tree/{categoryId}` | ngoài phạm vi; không có đối chiếu |
| carts | không có | 6: `POST /carts`, `POST /carts/{id}`, `GET/DELETE /carts/{cartId}`, `PUT /carts/{cartId}/product/quantity`, `DELETE /carts/{cartId}/product/{productId}` | chỉ khảo sát và PR-5 |

- `security` (`apiAuth`, bearer) chỉ khai ở ba `DELETE`; `POST`, `PUT` của danh mục không khai `security` ở cả hai bản.
- Operation chỉ có ở một bản (`GET /categories/{categoryId}` của with-bugs, giỏ hàng và `GET /categories/tree/{categoryId}` của sprint5) không có đối chiếu hai bản.
- Phân trang: phản hồi có `current_page`, `last_page`, `per_page` (9), `total`; đặc tả with-bugs không khai tham số `page` cho `GET /products` và `GET /products/search`, sprint5 có khai.
- Schema `PaginatedProductResponse` của with-bugs khai `next_page_url`, `path`, `prev_page_url` kiểu `integer` (giá trị thật là chuỗi hay `null`).

## 2. Hành vi quan sát

| Mã | Quan sát | with-bugs | sprint5 | Câu hỏi |
|---|---|---|---|---|
| O-01 | `GET /products?is_rental=false` | 3 sản phẩm, đều `is_rental` = 1 (Excavator, Bulldozer, Crane) | 50 sản phẩm, đều `is_rental` = false | Q9 |
| O-02 | `GET /products?by_brand=<hãng 1>` so với danh sách không lọc | 27 sản phẩm, gồm 3 sản phẩm cho thuê không có ở danh sách mặc định (26) | 40, không có sản phẩm cho thuê | Q10 |
| O-03 | `GET /products/search?q=Claw` | có `Hammer` (tên không chứa "Claw"); `q=steel` trả 18 sản phẩm, không tên nào chứa "steel" | chỉ ba tên chứa "Claw"; `q=steel` trả 0 | Q12 |
| O-04 | `q=hammer` không trả `Sledgehammer`; `q=ammer` trả rỗng; không phân biệt hoa thường | như nhau | như nhau | Q12 |
| O-05 | `by_category=<loại cha>` (Hand Tools, Power Tools) | 0 sản phẩm | 0 sản phẩm | Q11 |
| O-06 | `page=0`, `page=-1` trả 200 (trang 1); `page=999` trả 200, `data` rỗng | như nhau | như nhau | Q13 |
| O-07 | `GET /products?between=&sort=0` | 500 | 500 | Q15 |
| O-08 | Hợp các trang của danh sách mặc định | 26 = `total`, không trùng | 50 = `total`, không trùng | không |
| O-09 | Sắp xếp giá, tên tăng / giảm qua mọi trang | đúng | đúng | không |
| O-10 | `GET /products/{id}/related` | 4 sản phẩm cùng loại, không gồm chính nó | như with-bugs | không |
| O-12 | `GET /products/search?q=cra`, `q=exc` | trả Crane, Excavator (cho thuê) | như with-bugs | Q16 |
| O-13 | Tách từ của tìm kiếm: `q=with` | 16 kết quả | 0 kết quả; `head` khớp `Cross-head`, `set` khớp `(Set)`; cả hai bản nhận từ khoá 2 ký tự (`q=sa`) | Q12 |
| O-11 | Route ngoài đặc tả `GET /logs/laravel.log` (biết từ lần thăm dò của topic) | mở | không | ngoài phạm vi (`fuzz-plan.md` mục 7) |

- Quan sát chỉ là đầu vào cho câu hỏi; không quan sát nào là bug khi chưa có câu trả lời (C-09, FZ-14).
- Dữ liệu seed khác nhau giữa hai bản (with-bugs 26 sản phẩm thường + 3 cho thuê, 10 hãng; sprint5 50 + 3, 2 hãng), nên số đếm không so trực tiếp.

## 3. Bảng phủ dự kiến

Operation × loại kiểm của with-bugs (vai `triage`); FR-01 chạy `--checks all` nên mọi operation có đủ năm cột check của Schemathesis. Cột "Xác thực" chỉ có nghĩa ở operation khai `security`; cột "Thuộc tính" là PR chạm operation đó.

| Operation | 5xx | Mã trạng thái | Schema phản hồi | Dữ liệu sai bị từ chối | Dữ liệu đúng được nhận | Xác thực | Thuộc tính |
|---|---|---|---|---|---|---|---|
| `GET /products` | FR-01 | FR-01 | FR-01 | FR-01 | FR-01 | — (không `security`) | PR-1, PR-2, PR-3, PR-7a, PR-7b |
| `GET /products/search` | FR-01 | FR-01 | FR-01 | FR-01 | FR-01 | — | PR-6 |
| `GET /products/{productId}`, `GET /products/{productId}/related` | FR-01 | FR-01 | FR-01 | FR-01 | FR-01 | — | — (đọc một bản ghi: rủi ro Thấp, kế hoạch test mục 3) |
| `POST /products` | FR-01 (khảo sát) | FR-01 | FR-01 | FR-01 | khảo sát: không có ca được nhận (id hãng, loại, ảnh) | — (Q17) | — (thao tác ghi) |
| `PUT /products/{productId}` | FR-01 | FR-01 | FR-01 | FR-01 | FR-01 | — (Q17: ghi không token ngoài khả năng đo) | — (thao tác ghi: AC-1 qua fuzz) |
| `DELETE /products/{productId}`, `/brands/{brandId}`, `/categories/{categoryId}` | FR-01 | FR-01 | FR-01 | FR-01 | FR-01 | FR-01 (`ignored_auth`, AC-5) | — (thao tác ghi: AC-1 qua fuzz) |
| 5 operation còn lại của brands (`GET`, `POST`, `GET/PUT /{brandId}`, `/search`) | FR-01 | FR-01 | FR-01 | FR-01 | FR-01 | — | PR-7b đọc `GET /brands` |
| 6 operation còn lại của categories (`/tree`, `GET`, `POST`, `GET/PUT /{categoryId}`, `/search`) | FR-01 | FR-01 | FR-01 | FR-01 | FR-01 | — | PR-7b đọc `GET /categories` |

- sprint5 (bảng phủ rút gọn): 19 operation chung có cùng năm cột check qua FR-02 (vai `reference`, chỉ ghi chữ ký); cột Thuộc tính giống with-bugs (PR-1, PR-2, PR-3, PR-6, PR-7a, PR-7b chạy lại làm đối chiếu); 6 operation giỏ hàng: năm cột check ở mức khảo sát, thuộc tính PR-5; cột Xác thực: `DELETE /carts/{cartId}`, `DELETE /carts/{cartId}/product/{productId}` khai `security`, chỉ khảo sát.
- Ô ngoài phạm vi: lọc theo loại cha (Q11), tìm nhiều từ (O-04), route ngoài đặc tả (O-11).
