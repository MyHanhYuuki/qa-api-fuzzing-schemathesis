# Review: test-impl, toolshop-catalog-cart

Biên bản review bước 2 (test-impl) của feature toolshop-catalog-cart, soát trước HITL #2 ủy quyền.

- **Ngày · Reviewer**: 2026-12-25 · qa-reviewer
- **Phiên bản soát**: dd545c8 cộng cây làm việc chưa commit
- **Kết luận**: Cần sửa
- **Số phát hiện**: Nghiêm trọng 0, Lớn 1, Nhỏ 8, Nghi ngờ 1
- **Phạm vi · Nguồn đối chiếu**: `test-cases.csv`, `fuzz-plan.md`, `fuzz/scope.json`; `q-and-a.md`, `requirement/requirement.md`, `viewpoint.csv`, `intake.md`; CK-TI, CK-FZ-04 → CK-FZ-08

Lý do kết luận: cấu hình fuzz, phạm vi và đối chứng âm khớp nhau và kiểm được; còn một phát hiện Lớn: kết quả mong đợi của TC-011 hẹp hơn và khác câu trả lời Q12 nguyên văn, sửa cục bộ một dòng TC.

## Phạm vi và cách kiểm (đã chạy / mở / đo những gì)

- Đọc hết `test-cases.csv` (13 TC, tự đếm), `fuzz-plan.md` mục 1 → 7, `fuzz/scope.json` mục `features.toolshop-catalog-cart`, `q-and-a.md` (17 câu, bảng Cổng ủy quyền), `requirement/requirement.md` (AC-1 → AC-8), `viewpoint.csv` (VP-01 → VP-13).
- Máy kiểm: `check_docs.py` 0 lỗi 0 cảnh báo; `check_fuzz.py` (luật tĩnh CF-0 → CF-11, gồm CF-1 đọc `scope.json`) 0 lỗi 0 cảnh báo.
- So tập operation của `scope.json` với đặc tả đã tải bằng script đọc JSON: with-bugs có 20 operation khớp `^/(products|brands|categories)`, hiệu đối xứng với `operations` rỗng; sprint5: 25 tên của `include_name` đều có trong đặc tả, `operations` bằng `include_name`; `GET /categories/{categoryId}` chỉ có ở with-bugs (khớp `fuzz-plan.md` mục 5); ba `DELETE` danh mục khai `security` ở cả hai bản.
- Đọc code thuộc tính (`tests/properties/toolshop-catalog-cart/`), `tests/conftest.py` (profile), `tests/negative-controls/toolshop-catalog-cart/test_nc.py`, `scripts/lib/report.py` (cách xử lý vai `reference`, `survey_operations`) chỉ để xét tính khả thi của TC; không soát phong cách code.
- `GET` chỉ đọc tới hai đích: `/products/search?q=ham` (8091, 8092), `/products?between=price,0,100&page=1`, `/products?between=price,0,200&page=1` (8091, 8092). Không gửi `POST`, `PUT`, `DELETE`, không chạy Schemathesis.

## Checklist (mục 5: mã CK, Đạt / Không đạt + bằng chứng)

| Mã | Kết quả | Bằng chứng |
|---|---|---|
| CK-TI-01 | Đạt | VP-01 → VP-11 (trong phạm vi) đều có TC: VP-01 TC-001, VP-02 TC-002, VP-03 TC-010, VP-04 TC-011, VP-05 TC-012, TC-013, VP-06 TC-003, VP-07 và VP-08 TC-004, VP-09 và VP-10 TC-005, VP-11 TC-006 → TC-009; chưa có bug đã biết (chưa có `defects.md`); O-07 xem B-04 |
| CK-TI-02 | Đạt | Property-based 6 TC, State machine 1, Fuzzing 2, Error Guessing 4; state machine PR-5 phủ ba quy tắc (thêm, gán, xoá) và bất biến tổng tiền |
| CK-TI-03 | Không đạt | TC-011 hẹp hơn Q12 (A-01); TC-003, TC-004, TC-005 chưa đo được đủ (B-01, B-02) |
| CK-TI-04 | Đạt | Mỗi TC một PR, một FR hay một NC; điều kiện trước ghi CSDL vừa seed, bản, biến `QA_NC` |
| CK-TI-05 | Đạt | Không mật khẩu; tài khoản qua biến môi trường; priority theo kế hoạch test mục 3 (thuộc tính, triage `high`; đối chiếu, NC `medium`) |
| CK-TI-06 | Đạt | TC-012, TC-013 tách PR-7a, PR-7b theo câu hỏi khác nhau (Q9 với Q10, Q11) |
| CK-TI-07 | Không áp dụng | Topic API, không có trang của feature khác |
| CK-TI-08 | Không áp dụng | Không có mục "Thay đổi sau HITL #1" ở bước này; câu trả lời được viết trước khi tạo TC |
| CK-TI-09 | Không áp dụng | Chưa tới HITL #3 |
| CK-FZ-04 | Đạt | PR-1, PR-2, PR-3, PR-5, PR-6, PR-7a, PR-7b có TC; 20 operation with-bugs có TC-004, 25 operation sprint5 có TC-005; cột `part` chỉ dùng `properties`, `fuzz`, `negative`, khớp `PARTS` của `scripts/run_tests.py` |
| CK-FZ-05 | Đạt | Mỗi lần chạy một tham số lọc (`include_path_regex`, `include_name`); tập operation khớp HITL #0 (`intake.md` mục 5); `POST /products` ở `survey_operations` kèm lý do (`fuzz-plan.md` mục 1, 2); id ULID của sprint5 xử lý bằng vai `reference` (FZ-09), khớp code `scripts/lib/report.py` (operation không có ca được nhận ghi `not_comparable`, không làm `incomplete`) |
| CK-FZ-06 | Đạt | Mọi PR có oracle trỏ AC hay Qn (`fuzz-plan.md` mục 3), không trỏ kết quả chạy; mô hình PR-5 viết theo Q3, Q4; PR-5 chỉ sprint5; thuộc tính danh mục chạy cả hai bản có quyết định và lý do (mục 3, ý 2 và 3) |
| CK-FZ-07 | Đạt | NC-1, NC-2 ghi hiệu tập đúng một chữ ký; NC-3 ghi ví dụ thu nhỏ `brand=None, page=1`; NC-4 ghi chuỗi add → add cùng sản phẩm; proxy NC-2 loại `/brands/search`; code `test_nc.py` kiểm đúng các tập và ví dụ này |
| CK-FZ-08 | Đạt | Seed 42, `-n` 50, bốn pha, `checks` `all`, `exclude_checks` rỗng, `--workers 1`, không `--baseline`, không `--max-time`; ngưỡng FG-05 có số (400, 500) và bằng `min_cases`; settings `official`: 30 ví dụ, `stateful_step_count` 10, khớp `tests/conftest.py`; lý do của con số xem B-03 |

## A. Phát hiện mới (đã kiểm chứng trên sản phẩm thật)

| # | Vấn đề | Bằng chứng | Mức | Đề xuất |
|---|---|---|---|---|
| A-01 | Kết quả mong đợi của TC-011 hẹp hơn và khác Q12 nguyên văn. TC ghi "Mọi kết quả có từ bắt đầu bằng từ khoá", trong khi Q12 (a) chỉ đòi kết quả chứa từ khoá trong tên (chuỗi con, khớp giữa từ được chấp nhận); vế "không bỏ sót" thiếu điều kiện từ khoá (≥ 3 ký tự, không phải từ nối) và thiếu sản phẩm cho thuê (Q16). Theo câu chữ của TC, một kết quả đúng theo Q12 sẽ bị đọc là lỗi | Đã kiểm chứng: `GET /products/search?q=ham` trên cả 8091 và 8092 trả 7 sản phẩm, gồm `Sledgehammer` (không từ nào bắt đầu bằng "ham"): Q12 chấp nhận, TC-011 coi là sai. Code `catalog.py :: may_find` theo Q12 (chuỗi con), nên TC và code nói hai điều khác nhau; RTM sẽ ghi "đạt" cho một câu mong đợi không phải điều code kiểm (C-10, LC-16) | Lớn | Viết lại `expected_result` của TC-011 theo Q12 và Q16 nguyên văn, ví dụ: "Mọi kết quả chứa từ khoá trong tên (chuỗi con, không phân biệt hoa thường); mọi sản phẩm của danh mục, gồm sản phẩm cho thuê, có một từ trong tên bắt đầu bằng từ khoá (≥ 3 ký tự, không phải with, and, for, the) đều có trong kết quả, đọc mọi trang"; sửa tiêu đề cho khớp ("khớp tên theo Q12") |
| A-02 | TC-002 và AC-3 nói "trên mọi trang" nhưng chiến lược PR-1 chỉ sinh trang 1 → 3; trên sprint5 các khoảng giá có tới 5 → 6 trang nên trang 4 → 6 không bao giờ được kiểm | Đã kiểm chứng: 8092 `between=price,0,100` có `last_page` 5, `between=price,0,200` có `last_page` 6; 8091 cùng hai khoảng có `last_page` 3, nên trên with-bugs miền trang được phủ đủ. `fuzz-plan.md` mục 3 dòng PR-1: "trang 1–3" | Nhỏ | Sinh trang theo `last_page` của chính khoảng (hay đọc mọi trang bằng `all_pages`), hoặc ghi giới hạn "trang 1 → 3" ở `expected_result` của TC-002 và mục 6 của `fuzz-plan.md` |

## B. Thiếu sót

| # | Vấn đề | Bằng chứng | Mức | Đề xuất |
|---|---|---|---|---|
| B-01 | Kết quả mong đợi của TC-003 chưa đo được theo Q3, Q4: chỉ ghi "Giỏ của API bằng mô hình sau mỗi bước; tổng tiền khớp" | `test-cases.csv` TC-003; Q3 (cộng dồn, gán, bỏ dòng), Q4 (Σ số lượng × `product.price`, làm tròn 2 chữ số ở tổng, chưa trừ giảm giá, bằng tổng theo giá danh mục) | Nhỏ | Ghi đủ ba quy tắc và cách tính tổng vào `expected_result` |
| B-02 | TC-004 nối AC-5 nhưng mong đợi không nói gì về 401 của ba `DELETE` không token (check `ignored_auth`) và không ghi ngưỡng FG-05; TC-005 ghi "Lần chạy trọn vẹn", không đo được | `test-cases.csv` TC-004, TC-005; `fuzz/scope.json` `min_cases` 400, 500 | Nhỏ | TC-004: thêm "≥ 400 ca; `DELETE` của products, brands, categories không token trả 401 (`ignored_auth` không báo)"; TC-005: "không `run-error`, `invalid-env`, `incomplete`; ≥ 500 ca; chữ ký ghi cho `diff_versions.py` và khảo sát" |
| B-03 | Ngưỡng FG-05 có số nhưng không có căn cứ: "20 ca mỗi operation" không đối chiếu với số ca thật ở `-n` 50 (lần thăm dò của topic: 1 241 ca) | `fuzz-plan.md` mục 2 bảng cấu hình | Nhỏ | Thêm một câu: ngưỡng là sàn bắt `-n` hay số ca thực tế quá nhỏ, khoảng một phần ba số ca kỳ vọng; chỉnh sau lần nháp nếu số ca thật khác xa |
| B-04 | O-07 (`GET /products?between=&sort=0` trả 500 ở cả hai bản) không có TC tất định; chỉ trông vào Schemathesis tự sinh `between` rỗng | `spec-review.md` O-07; Q15 ghi ảnh hưởng "triage ST101 `GET /products`"; `between` khai kiểu chuỗi ở cả hai đặc tả nên pha coverage nhiều khả năng sinh chuỗi rỗng, nhưng chưa kiểm | Nghi ngờ | Cách kiểm: ở lần nháp, xem chữ ký `ST101 GET /products` có trong triage nháp của with-bugs không; không có thì thêm ví dụ tường minh (pha examples) hay một TC riêng |

## C. Không nhất quán giữa các file

| # | Vấn đề | Bằng chứng | Mức | Đề xuất |
|---|---|---|---|---|
| C-01 | Nhãn đầu `fuzz-plan.md` ghi "Câu hỏi liên quan: Q1 → Q15" trong khi mục 3 và 6 dùng Q16, Q17 | `fuzz-plan.md` dòng nhãn "Câu hỏi liên quan"; mục 3 dòng PR-6, mục 6 ý cuối | Nhỏ | Đổi thành Q1 → Q17 |
| C-02 | Cột `notes` của TC thiếu câu hỏi mà oracle dùng: TC-011 chỉ ghi Q12 (oracle PR-6: Q12, Q14, Q16); TC-001 để trống dù Q14 ghi ảnh hưởng tới PR-2 | `test-cases.csv` TC-001, TC-011; `fuzz-plan.md` mục 3; `q-and-a.md` Q14 cột "Ảnh hưởng tới test" | Nhỏ | TC-011 `notes` = `Q12;Q14;Q16`; TC-001 `notes` = `Q14` |
| C-03 | Chiến lược PR-5 ở `fuzz-plan.md` ghi "số lượng 1–10", code dùng 1 → 5 cho thêm và 1 → 10 cho đổi số lượng | `fuzz-plan.md` mục 3 dòng PR-5; `test_pr5_cart.py :: CartMachine.add` | Nhỏ | Ghi đúng hai miền ở `fuzz-plan.md` (hay thống nhất code) |
| C-04 | `intake.md` mục 5 ghi thuộc tính danh mục chạy "trên with-bugs", `fuzz-plan.md` mục 3 và `scope.json` chạy cả hai bản. Quyết định đã có lý do ở `fuzz-plan.md`, nhưng phiếu HITL #0 chưa phản ánh | `intake.md` mục 5 dòng "Thuộc tính nghiệp vụ"; `fuzz/scope.json` `properties.sprint5` | Nhỏ | Thêm dòng vào "Lịch sử thay đổi" của `intake.md` (hay ghi chú ở mục 5) trỏ quyết định ở `fuzz-plan.md` mục 3; chủ đồ án xác nhận cùng HITL #0 (xem review khởi động của project-manager) |

## D. Sai kỹ thuật / sai chuẩn

Không có phát hiện. Khác biệt có chủ ý so với bộ mẫu của pipeline (mục 2.3: PR-1, PR-2 chỉ with-bugs) đã ghi lý do ở `fuzz-plan.md` mục 3, kèm luật dừng khi thuộc tính đỏ trên sprint5.

## E. Đề xuất quy trình

| # | Vấn đề | Bằng chứng | Mức | Đề xuất |
|---|---|---|---|---|
| E-01 | Máy kiểm không so `expected_result` của TC thuộc tính với câu trả lời Qn nên A-01 lọt qua cả `check_docs.py` lẫn bước tạo TC | A-01 | Nhỏ | Khi tạo TC thuộc tính, chép câu then chốt của câu trả lời Qn vào `expected_result` thay vì tóm lại; reviewer đối chiếu từng TC thuộc tính với Qn nguyên văn |

## Việc cần làm trước khi sang bước sau (xếp theo mức độ)

1. Lớn: sửa TC-011 theo A-01; orchestrator tự kiểm hay lượt 2 trước khi đặt `status` = `approved` và ghi `Chốt HITL #2`.
2. Nhỏ: A-02, B-01, B-02, B-03, C-01, C-02, C-03, C-04 (sửa trong cùng lượt được, không đổi cấu hình fuzz).
3. Nghi ngờ: B-04 kiểm ở lần nháp của bước 3.

## Xử lý sau review

| # | Xử lý | Ghi chú |
|---|---|---|
| A-01 | Sửa | `expected_result` của TC-011 viết theo đúng Q12 (chuỗi con cho chiều "chỉ trả đúng", đầu từ ≥ 3 ký tự, không từ nối, gồm sản phẩm cho thuê cho chiều "không bỏ sót"); orchestrator tự kiểm với `catalog.may_find`, `must_find` |
| A-02 | Sửa | PR-1 sinh trang 1–6 (trang sau `last_page` bị loại), TC-002 và `fuzz-plan.md` ghi theo |
| B-01 | Sửa | TC-003 nêu quy tắc đo được theo Q3, Q4 |
| B-02 | Sửa | TC-004 thêm ≥ 400 ca và AC-5 (`ignored_auth`); TC-005 nêu kết cục hợp lệ, không `missing_auth`, ≥ 500 ca |
| B-03 | Sửa | `fuzz-plan.md` mục 2 ghi cách tính ngưỡng (20 × số operation, phiếu môi trường mục 3) |
| C-01 | Sửa | Đầu `fuzz-plan.md` ghi Q1 → Q17 |
| C-02 | Sửa | `notes` của TC-011 là Q12;Q14;Q16, TC-001 là Q14 |
| C-03 | Sửa | `fuzz-plan.md` ghi thêm 1–5, đổi số lượng 1–10 (khớp code) |
| C-04 | Sửa | `intake.md` mục 5 và lịch sử thay đổi |
| B-04 | Kiểm ở bước 3 | Lần nháp kiểm chữ ký ST101 `GET /products` (O-07) |
