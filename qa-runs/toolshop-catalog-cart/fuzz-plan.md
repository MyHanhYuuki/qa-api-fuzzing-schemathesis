# Kế hoạch fuzz: toolshop-catalog-cart

Phạm vi, cấu hình Schemathesis, thuộc tính, đối chứng âm và so hai bản của feature `toolshop-catalog-cart`.

- **Chốt HITL #2**: ủy quyền cho orchestrator, xem bảng Cổng ủy quyền của q-and-a.md
- **Hệ thống**: `testsmith-io/practice-software-testing` release 2.5 = commit `9e7736c3841ec2bbb9a6822c9e6602353b7b9a65`; ảnh và digest ở `sut/sources.json`, `docker-compose.yml`
- **Đặc tả**: `specs/with-bugs.json`, `specs/sprint5.json` theo commit trên; SHA-256 ở `sut/sources.json`
- **Câu hỏi liên quan**: Q1 → Q17 (`q-and-a.md`)

## 1. Phạm vi từng bản

| Bản | Vai | Bộ lọc (một loại) | Số operation | Operation khảo sát | Lý do |
|---|---|---|---|---|---|
| with-bugs | `triage` | `include_path_regex` `^/(products\|brands\|categories)` | 20 | `POST /products` | Phạm vi triage đã duyệt ở HITL #0; `POST /products` cần id hãng, loại, ảnh có thật mà Schemathesis không sinh được (xem mục 2) |
| sprint5 | `reference` | `include_name`, 25 tên | 25 | 6 operation giỏ hàng | 19 operation danh mục chung để so hai bản; giỏ hàng chỉ có ở bản này nên chỉ khảo sát |

Danh sách operation từng bản: `fuzz/scope.json`, mục `features.toolshop-catalog-cart`.

## 2. Cấu hình Schemathesis

| FR | Bản | Tài khoản (vai) | Seed | `-n` | Pha | Check, loại trừ (quyết định) | Ngưỡng số ca (FG-05) | TC |
|---|---|---|---|---|---|---|---|---|
| FR-01 | with-bugs | quản trị (Q1) | 42 | 50 | examples, coverage, fuzzing, stateful | all; không loại trừ (Q5: ST204 xếp `noise` ở triage, không tắt check) | 400 (20 × 20 operation) | TC-004 |
| FR-02 | sprint5 | quản trị (Q1) | 42 | 50 | examples, coverage, fuzzing, stateful | all; không loại trừ | 500 (20 × 25 operation) | TC-005 |

- Ngưỡng FG-05 theo cách tính của phiếu môi trường mục 3: 20 ca × số operation trong lệnh (with-bugs 20, sprint5 25); lần thăm dò của topic cho 1 241 và 1 425 ca với cùng seed, `-n`, nên ngưỡng chặn lần chạy bị cắt bớt chứ không sát số thật.
- `--workers 1`, không `--max-time`, không `--baseline`; lệnh do `run_tests.py` dựng từ `fuzz/scope.json` (FZ-07).
- Operation chỉ nhận 4xx: `POST /products` của with-bugs (id hãng, loại, ảnh do fuzz sinh không tồn tại) để ở `survey_operations`; ở sprint5 mọi operation có id ULID gần như chỉ nhận 404, bản này vai `reference` nên không làm lần chạy `incomplete`, `diff_versions.py` ghi "không so được" (FZ-09).

## 3. Thuộc tính

| PR | Thuộc tính | Oracle | Bản | Chiến lược sinh | Settings | TC |
|---|---|---|---|---|---|---|
| PR-1 | Lọc khoảng giá: mọi sản phẩm trả về có giá trong `[a, b]`, trên mọi trang | AC-3; Q2 | both | `a` 0–200, độ rộng 0–100, trang 1–6 (trang sau `last_page` bị loại); test chặn dữ liệu rỗng | profile `official` (30 ví dụ) | TC-002 |
| PR-2 | Sắp xếp giá tăng: không giảm trong trang và qua ranh giới trang | AC-2 | both | hãng (chỉ số trong `GET /brands`) hay không, trang 1–6; test chặn dữ liệu rỗng | như trên | TC-001 |
| PR-3 | Phân trang: các trang 1 → `last_page` hợp lại đúng `total`, không trùng, `last_page` = ⌈`total` / `per_page`⌉ | AC-6; Q13, Q14 | both | hãng hay không, sắp xếp (không, giá, tên, tăng / giảm), khoảng giá hay không | như trên | TC-010 |
| PR-6 | Tìm kiếm: mọi kết quả chứa từ khoá trong tên; mọi sản phẩm của danh mục (gồm sản phẩm cho thuê) có một từ trong tên bắt đầu bằng từ khoá đều có trong kết quả; đọc mọi trang của kết quả | AC-7; Q12, Q14, Q16 | both | từ khoá là phần đầu (≥ 3 ký tự) của một từ trong tên sản phẩm không cho thuê, bỏ từ nối (Q12), đổi hoa thường ngẫu nhiên; "từ" là chuỗi liền nhau gồm chữ cái và chữ số, mọi ký tự khác là ranh giới | như trên | TC-011 |
| PR-7a | `is_rental=true` chỉ trả sản phẩm cho thuê, `is_rental=false` chỉ trả sản phẩm không cho thuê | AC-8; Q9 | both | giá trị `true` / `false`, trang 1–3 | như trên | TC-012 |
| PR-7b | Lọc theo hãng hay loại lá chỉ trả sản phẩm đúng hãng, đúng loại, không lẫn sản phẩm cho thuê | AC-8; Q10, Q11 | both | hãng hay loại lá theo chỉ số trong danh mục, trang 1–3 | như trên | TC-013 |
| PR-5 | Giỏ hàng (state machine): thêm, đổi số lượng, xoá theo chuỗi sinh; số lượng và tổng tiền luôn khớp mô hình | AC-4; Q3, Q4 | sprint5 | 5 sản phẩm đầu theo chỉ số; thêm 1–5, đổi số lượng 1–10 | 30 ví dụ, `stateful_step_count` 10 | TC-003 |

- Mô hình tham chiếu PR-5: thêm sản phẩm đã có thì cộng dồn, đổi số lượng là gán, xoá bỏ dòng; tổng = Σ số lượng × `product.price`, làm tròn 2 chữ số (Q3, Q4).
- Thuộc tính danh mục chạy trên cả hai bản: ở with-bugs là phép thử; ở sprint5 là đối chiếu rằng oracle thoả được trên bản sạch, giảm rủi ro thuộc tính đỏ vì oracle sai. Kết quả của sprint5 không thay kết quả của with-bugs.
- Thuộc tính đỏ trên sprint5: dừng, mở câu hỏi ở mục "Sau HITL #1" của `q-and-a.md` (oracle sai hay sprint5 có lỗi), không sửa oracle trước câu trả lời. sprint5 không phải bản không lỗi (O-07 trả 500 ở cả hai bản) và chỉ có 2 hãng, nên đối chiếu theo hãng của PR-2, PR-7b yếu.
- Hai bản khác kiểu dữ liệu: oracle chuẩn hoá `is_rental` về bool, đọc `brand.id`, `category.id` lồng (with-bugs có thêm `brand_id`, `category_id`) bằng hàm chung `tests/properties/toolshop-catalog-cart/catalog.py`.
- Tập kỳ vọng của PR-6 và miền loại lá của PR-7b đọc từ chính bản đang test; fixture của PR-6 kiểm danh sách đọc được đúng `total` trước khi so, sai thì là lỗi testware (`error`), không đỏ thuộc tính.
- Không gian đầu vào nhỏ: 10 hãng (with-bugs) hay 2 hãng (sprint5) × 3–6 trang, nên 30 ví dụ gần như vét hết miền của PR-2, PR-7; không gọi là "hàng trăm ca".
- Mọi lựa chọn dữ liệu theo chỉ số trong danh mục vừa seed (không viết cứng id), nên ví dụ thu nhỏ không chứa ULID và giống nhau giữa các lần chạy.

## 4. Đối chứng âm

| NC | Phá gì | Phải thấy | Bản | TC |
|---|---|---|---|---|
| NC-1 | Bản sao tạm của đặc tả: phản hồi 200 của `GET /products/{productId}` thêm trường bắt buộc giả; lọc đúng operation, chỉ check `response_schema_conformance` | Hiệu tập (phá − đối chứng) bằng đúng `{ST108 GET /products/{productId}}` | with-bugs | TC-006 |
| NC-2 | Proxy đột biến trong mạng compose trả 500 cho `GET` khớp `/brands/{id}`, loại `/brands/search` | Hiệu tập bằng đúng `{ST101 GET /brands/{brandId}}` | with-bugs | TC-007 |
| NC-3 | Oracle PR-2 đảo chiều (`QA_NC=NC-3`) | PR-2 đỏ đúng một test, ví dụ thu nhỏ `brand=None, page=1` | with-bugs | TC-008 |
| NC-4 | Mô hình PR-5 gán thay vì cộng dồn (`QA_NC=NC-4`) | PR-5 đỏ, chuỗi thu nhỏ add → add cùng sản phẩm | sprint5 | TC-009 |

## 5. So hai bản

- Giao operation: 19 (20 operation danh mục của with-bugs trừ `GET /categories/{categoryId}`, chỉ with-bugs có).
- `python scripts/diff_versions.py toolshop-catalog-cart` xếp chữ ký `chỉ with-bugs`, `chỉ sprint5`, `cả hai`, `không so được`; kết quả là bằng chứng phụ, ghi ở cột "Bản" của triage, không là oracle (FZ-15, RN-02).

## 6. Giới hạn đã biết

- Giỏ hàng chỉ có ở sprint5: không có đối chiếu khác biệt cho PR-5 và khảo sát giỏ hàng.
- sprint5: operation có id ULID gần như chỉ nhận 404 với dữ liệu sinh tự động; vai `reference` chỉ ghi chữ ký và độ phủ.
- PR-6 chỉ thử từ khoá một từ; tìm nhiều từ (O-04, "Long Nose") chưa có quy tắc.
- PR-7b chỉ dùng loại lá (Q11).
- Thao tác ghi danh mục không token (Q17): đặc tả không khai `security` cho `POST`, `PUT` nên Schemathesis không kiểm; không có test ở đợt này.

## 7. Ứng viên bug ngoài phạm vi

| Quan sát | Vì sao ngoài phạm vi | Đợt / topic nên nhận |
|---|---|---|
| O-11: with-bugs mở route ngoài đặc tả `GET /logs/laravel.log` (biết từ lần thăm dò của topic; không gửi request ở đợt này) | Route ngoài đặc tả, không thuộc 20 operation đã duyệt | Đợt bảo mật, topic `security-web-api` |

## Lịch sử thay đổi

| Ngày | Thay đổi | Lý do | Cổng |
|---|---|---|---|
| 2026-12-25 | Tạo kế hoạch: mục 1 → 3 ở bước 1, mục 4 → 7 ở bước 2 | pipeline mục 4 bước 1, 2 | HITL #1, #2 |
| 2026-12-25 | Sửa theo review bước 2 (TC-011, PR-1 trang 1–6, ngưỡng FG-05, PR-5 số lượng); chốt HITL #2: TC `approved`, cấu hình, NC, ngưỡng | `reviews/review-test-impl.md`; cổng ủy quyền | HITL #2 |
