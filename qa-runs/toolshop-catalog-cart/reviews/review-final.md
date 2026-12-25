# Review: final, toolshop-catalog-cart

Biên bản review cuối và soát báo cáo hoàn tất của feature toolshop-catalog-cart, gồm soát an toàn trước khi công bố repo.

- **Ngày · Reviewer**: 2026-12-25 · qa-reviewer
- **Phiên bản soát**: 8a0773e, cộng bốn file chưa commit: `README.md`, `docs/bao-cao-hoan-tat.md`, `docs/ai-log.md`, `docs/ke-hoach-kiem-thu.md`
- **Kết luận**: Cần sửa
- **Số phát hiện**: Nghiêm trọng 0, Lớn 3, Nhỏ 7, Nghi ngờ 1
- **Phạm vi · Nguồn đối chiếu**: `run-results/run-20261225T043259Z.json`, `triage.md`, `defects.md`, `rtm.md`, `diff-versions.md`, `test-cases.csv`, `q-and-a.md`, `schemathesis-report/`, `docs/qa-kit/pipeline-api-fuzzing-schemathesis.md` mục 11, `docs/qa-kit/template-test-completion-report-core.md`

Lý do kết luận: số liệu chính khớp hồ sơ lần chính thức và máy kiểm sạch, nhưng còn ba điểm Lớn sửa được cục bộ: cassette đã commit chứa mã nguồn Toolshop, báo cáo thiếu phần đánh giá tiêu chí kết thúc, và bảng quyết định HITL #3 mất người quyết, ngày ở sáu dòng.

## Phạm vi và cách kiểm (đã chạy / mở / đo những gì)

| Lệnh hay việc kiểm | Kết quả |
|---|---|
| `.venv/Scripts/python.exe -m pytest -q` | 114 passed |
| `.venv/Scripts/python.exe scripts/check_fuzz.py` | 0 lỗi, 0 cảnh báo |
| `.venv/Scripts/python.exe scripts/check_docs.py` | 0 lỗi, 0 cảnh báo (trước khi thêm biên bản này) |
| `.venv/Scripts/python.exe scripts/build_rtm.py toolshop-catalog-cart` | 13 TC có kết quả, 0 cảnh báo; `git status` sau đó: `rtm.md` không đổi |
| `.venv/Scripts/python.exe scripts/compare_draft.py toolshop-catalog-cart` | nháp `run-20261225T044409Z` khớp lần chính thức (31 test, 79 chữ ký) |
| Đếm lại từ hồ sơ lần chính thức bằng script Python | xem bảng "Đối chiếu số liệu" |
| `git ls-files`, quét JWT, `Bearer`, đường dẫn máy, e-mail trên mọi file đã commit và hai file mới | không JWT, không token (`[Filtered]`, `[REDACTED-JWT]`), không đường dẫn máy, e-mail chỉ có địa chỉ noreply của GitHub và một địa chỉ miền dành riêng `example.com` trong test đơn vị; tác giả và người commit của bốn commit là địa chỉ noreply |
| Mở `schemathesis-report/toolshop-catalog-cart/` | `RUN_ID` của cả hai bản là `run-20261225T043259Z`; có JSON, JUnit, cassette; không HAR, không ndjson, không cassette nháp |
| `GET /brands` chỉ đọc trên 127.0.0.1:8091, :8092 | 200 cả hai (bộ đang chạy lúc soát) |

### Đối chiếu số liệu

| Số liệu | README, báo cáo | Nguồn | Khớp |
|---|---|---|---|
| Kết cục, hợp lệ, commit | `failed` hợp lệ, `be2c3d0` | JSON: `outcome` failed, `valid` true, `commit` be2c3d0… | Có |
| with-bugs: operation, ca, chữ ký | 20 / 20, 1 241, 41 + 1 khảo sát | JSON: selected 20, tested 20, `test_cases` 1241, 41 chữ ký, `survey.findings` = `ST202 POST /products`, `untriaged` rỗng | Có |
| sprint5: operation, ca, chữ ký | 25 / 25, 1 425, 38 | JSON: 25, 25, 1425, 38 | Có |
| Thời gian fuzz | 46,5 giây; 55 giây | JSON: `seconds` 33,2 và 42,8 | Không (C-02) |
| Test | 31 test; PR-6, PR-7a, PR-7b đỏ trên with-bugs | JSON: 31 test, đúng ba test đỏ, NC-1 → NC-4 đều đạt với tập chữ ký hay ví dụ thu nhỏ mong đợi | Có |
| TC | 13 TC, Passed 10, known-bug fail 3 | `test-cases.csv` 13 dòng; RTM: TC-011, TC-012, TC-013 Failed | Có |
| Triage theo loại | real-bug 8, duplicate 17, spec-drift 10 (Q6 1, Q7 2, Q8 7), noise 6 | `triage.md` mục 2: 40 dòng, `ST204 *` gộp 2 chữ ký: 8, 17, 10, 6 | Có |
| Bug | 11; Critical 1, High 2, Medium 5, Low 3; P1 1, P2 7, P3 3 | `defects.md` bảng tổng | Có |
| AC | 8/8 có TC; theo RTM 6/8; theo bug mở 4/8 | `rtm.md`; cột AC của `defects.md` | Có (giới hạn của script ghi rõ) |
| So hai bản | 19 operation chung; chỉ sprint5 5, chỉ with-bugs 3, cả hai 14, không so được 24 | `diff-versions.md` | Có |

## Checklist (mục 5: mã CK, Đạt / Không đạt + bằng chứng)

| Mã | Kết quả | Bằng chứng |
|---|---|---|
| CK-FINAL-01 | Không đạt | Bảng "Định nghĩa xong" dưới: nhóm 1 còn dòng cổng ủy quyền chưa có ngày xác nhận; cassette chứa mã nguồn Toolshop (A-01) |
| CK-FINAL-02 | Đạt | Bảng "Đối chiếu số liệu"; RTM sinh lại không đổi |
| CK-FINAL-03 | Không đạt | `check_docs.py` sạch link và riêng tư; nhưng cassette công bố chứa mã nguồn có bản quyền (A-01) |
| CK-FINAL-04 | Đạt | Cấu trúc feature, máy kiểm, `compare_draft.py` dùng lại được cho feature sau |
| CK-FINAL-05 | Đạt | Báo cáo mục 2 có hai dòng bản công khai và môi trường chạy test; lịch sử ở "Change history" |
| CK-FINAL-06 | Không đạt | `q-and-a.md` bảng "Cổng ủy quyền": cột "Ngày xác nhận của chủ đồ án" trống cả bốn dòng (hạn 2027-01-08) |
| CK-CR-01 | Không đạt | Báo cáo mục 6 thiếu bảng tiêu chí kết thúc, "Exit criteria in detail", "Unresolved risks and open defects" (B-01) |
| CK-CR-02 | Không đạt | Số liệu khớp trừ thời gian fuzz lấy từ lần rút lại (C-02); khuyến nghị đặt ở đầu |
| CK-CR-03 | Không đạt | Người lập orchestrator, người soát qa-reviewer và project-manager (khác người lập); chưa có người duyệt, ngày (D-01) |
| CK-FZ-21 | Đạt | RTM sinh bằng `build_rtm.py`, chỉ dùng lần chính thức hợp lệ trên code hiện tại; TC-004 → TC-009 đạt cùng lần NC-1 → NC-4 đỏ đúng chỗ; `schemathesis-report/` chỉ của `run-20261225T043259Z` |

### Định nghĩa xong (pipeline mục 11, nhóm 1)

| Dòng | Kết quả | Bằng chứng |
|---|---|---|
| Đủ tài liệu mục 4; review mọi bước; hai máy kiểm 0 lỗi | Đạt | Sáu biên bản bước và biên bản này; `check_docs.py`, `check_fuzz.py` 0 lỗi; luật lượt 2 không ghi biên bản riêng (B-03) |
| Phạm vi khớp `scope.json`; operation không có ca được nhận có lý do | Đạt | 20 và 25 operation chọn, thử đủ; `POST /products` (with-bugs) và ba operation giỏ, các operation id ULID của sprint5 có ở "Giới hạn đã biết" |
| Một lần chính thức mỗi bản, JSON, JUnit, cassette đã che; mọi chữ ký triage có dòng; chữ ký `reference`, khảo sát liệt kê ở báo cáo | Không đạt | Token đã che, nhưng cassette chứa mã nguồn Toolshop (A-01); báo cáo chỉ liệt kê chữ ký `reference` "đáng chú ý" (B-02) |
| PR-n dưới profile `official`; NC-1 → NC-4 đỏ đúng chỗ | Đạt | JSON phần `tests`, `buckets` |
| So hai bản | Đạt | `diff-versions.md` |
| Bug có `curl` tái hiện ≥ 2 lần; `spec-drift` trả lời hay ghi mở; RTM bằng script | Đạt | `evidence/bugs/`, 11/11 tái hiện 2/2; báo cáo mục 6 ghi `spec-drift` mở |
| Quét riêng tư, token sạch; cổng ủy quyền có ngày xác nhận; review khởi động PM | Không đạt | Quét sạch; review khởi động có; cổng chưa có ngày xác nhận |

Nhóm 2 (sẵn sàng phát hành): không áp dụng theo kế hoạch test mục 7; báo cáo khuyến nghị không phát hành bản with-bugs (BUG-08 Critical, BUG-10, BUG-11 High mở).

## A. Phát hiện mới (đã kiểm chứng trên sản phẩm thật)

| # | Vấn đề | Bằng chứng | Mức | Đề xuất |
|---|---|---|---|---|
| A-01 | Cassette đã commit chứa mã nguồn PHP của Toolshop: trang lỗi debug (Laravel) của các ca 500 nhúng đoạn code theo từng khung stack (vd thân hàm `showRelated` của `app/Http/Controllers/ProductController.php`), cùng đường dẫn tệp của ứng dụng và framework. Trái câu "repo này không chứa mã, đặc tả hay ảnh của Toolshop" ở README , quy tắc "mã nguồn của Toolshop không commit" ở `CLAUDE.md` và giấy phép "All rights reserved". Đã kiểm chứng | `schemathesis-report/toolshop-catalog-cart/with-bugs/vcr-failures.yaml`: 1 trang debug (dòng 3231, khoảng 950 KB); `sprint5/vcr-failures.yaml`: 4 trang debug (tệp 4 MB); tìm `public function showRelated(` thấy 2 lần mỗi tệp, `public function validate(` 12 lần ở sprint5 | Lớn | Thêm bước che thân HTML của trang lỗi debug trong `redact.py` (thay bằng dấu chỗ, giữ mã trạng thái, `Content-Type`, độ dài gốc), chạy lại trên hồ sơ của `run-20261225T043259Z`, ghi ở `triage.md` và báo cáo rằng cassette được che thêm (không phải lần chạy mới); thêm test đơn vị cho bước che; sửa commit trước khi công bố |

## B. Thiếu sót

| # | Vấn đề | Bằng chứng | Mức | Đề xuất |
|---|---|---|---|---|
| B-01 | Báo cáo hoàn tất không đánh giá tiêu chí kết thúc: thiếu dòng "Exit criteria" ở bảng sai lệch, bảng "Exit criteria in detail" và mục "Unresolved risks and open defects" của khung; không câu nào nói nhóm 1 chưa đạt vì bốn cổng ủy quyền chưa có ngày xác nhận (khung, cách dùng ý 8). Mục 6 cũng không nêu hai sai lệch so với kế hoạch: ví dụ priority ở kế hoạch mục 5.1 đổi sau HITL #3 (v1.1, làm BUG-09 → BUG-11 thành P2 thay vì P1 theo bản 1.0); thuộc tính danh mục chạy thêm trên sprint5 sau HITL #0 | `docs/bao-cao-hoan-tat.md` mục 6; `docs/qa-kit/template-test-completion-report-core.md` mục 6; `docs/ke-hoach-kiem-thu.md` mục 7 ("Trạng thái ghi ở báo cáo hoàn tất"), `git diff` mục 5.1 | Lớn | Thêm bảng tiêu chí kết thúc theo khung: nhóm 1 Không đạt (cổng chưa xác nhận; các dòng khác theo bảng "Định nghĩa xong" ở trên), nhóm 2 không áp dụng; liệt kê rủi ro chưa xử lý và 11 bug `Deferred` có người chịu trách nhiệm; thêm hai dòng sai lệch so với kế hoạch; dòng "Results" ở đầu báo cáo ghi rõ nhóm 1 chưa đạt |
| B-02 | Báo cáo chỉ nêu các chữ ký `reference` "đáng chú ý" của sprint5, không liệt kê đủ 38 (pipeline mục 11 dòng 3) | `docs/bao-cao-hoan-tat.md` mục 3, "Chữ ký đối chiếu và khảo sát" | Nhỏ | Trỏ `diff-versions.md` cho chữ ký trên operation chung và liệt kê phần còn lại (giỏ hàng, `Stateful tests`), hoặc thêm phụ lục sinh bằng script |
| B-03 | Luật lượt 2 không có biên bản: bốn bước có phát hiện Lớn (test-design 6, test-impl 1, executor 2, defects 3) chỉ có bảng "Xử lý sau review", không có mục "Kiểm lại lượt 2" hay "Orchestrator tự kiểm"; báo cáo không nêu sai lệch này. Lượt soát này đã kiểm lại các điểm Lớn (mục "Kiểm lại lượt 2 của các bước trước"), không thấy sửa sót | `reviews/review-test-design.md`, `review-test-impl.md`, `review-executor.md`, `review-defects.md`; `docs/ai-log.md` #4 chỉ ghi "gộp lượt soát" | Nhỏ | Ghi sai lệch ở báo cáo mục 6 và `docs/ai-log.md` #4, trỏ mục kiểm lại của biên bản này; `review-defects.md` bỏ hai dòng trống trùng `N-01`, `N-02` ở bảng "Xử lý sau review" |

## C. Không nhất quán giữa các file

| # | Vấn đề | Bằng chứng | Mức | Đề xuất |
|---|---|---|---|---|
| C-01 | Bảng "Quyết định HITL #3" mất người quyết và ngày ở sáu dòng: cột cuối ghi id ca thay cho "orchestrator, 2026-12-25" và dòng thiếu dấu gạch đứng đóng bảng. Quyết định bug BUG-01, BUG-02, BUG-03, BUG-05 và hai quyết định `noise` (`ST204 *`, `ST201 GET /products`) không có hồ sơ ai quyết; việc ghi lại quyết định `noise` của Q5 ở HITL #3 (review khởi động PM-5) vì thế chưa trọn | `triage.md` mục 4, các dòng `ST101 GET /categories/search`, `ST101 Stateful tests`, `ST101 GET /products/{productId}/related`, `ST101 GET /products`, `ST204 *`, `ST201 GET /products` | Lớn | Điền "orchestrator (ủy quyền HITL #3), 2026-12-25" ở sáu dòng, đóng bảng đúng cú pháp |
| C-02 | Thời gian fuzz ở báo cáo là của lần chính thức đã rút lại, không phải của lần làm căn cứ | Báo cáo mục 3: 46,5 giây, 55 giây; `run-20261225T043259Z.json`: `seconds` 33,2 và 42,8; 46,5 và 55,0 là số của `run-20261225T035506Z` (hồ sơ rút lại, ngoài repo) | Nhỏ | Lấy số từ hồ sơ `run-20261225T043259Z` bằng script |
| C-03 | Báo cáo ghi "Bộ đã gỡ bằng `python scripts/stack.py down`" trong khi bộ đang chạy lúc soát | `GET /brands` trên 127.0.0.1:8091, :8092 trả 200 | Nhỏ | Gỡ bộ sau khi soát xong rồi giữ câu, hoặc bỏ câu khỏi báo cáo |
| C-04 | Kế hoạch test ghi "Phiên bản: 1.0" ở đầu trong khi lịch sử thay đổi đã có 1.1 | `docs/ke-hoach-kiem-thu.md` dòng 5 và mục "Lịch sử thay đổi" | Nhỏ | Đổi nhãn đầu thành 1.1 |
| C-05 | README ghi "sprint5 xanh toàn bộ" trong khi sprint5 có 38 chữ ký, gồm 5xx (`ST101`) ở `POST /brands`, `POST /categories`, `POST /products`, `PUT /products/{productId}` | `README.md` mục "Tóm tắt"; báo cáo mục 3 và mục 10 | Nhỏ | Viết "thuộc tính sprint5 xanh; fuzz sprint5 là đối chiếu, 38 chữ ký ghi lại, không triage" |

## D. Sai kỹ thuật / sai chuẩn

| # | Vấn đề | Bằng chứng | Mức | Đề xuất |
|---|---|---|---|---|
| D-01 | Mở đầu báo cáo lệch khung: gộp người soát vào "Prepared by", không có người duyệt và ngày duyệt (CK-CR-03); dòng "Biên bản soát" nằm trong mục "Môi trường" ở đầu, và mục này trùng vai với mục 2 của khung | `docs/bao-cao-hoan-tat.md` dòng 5, 11 → 13 | Nhỏ | Tách "Reviewed by", thêm "Approved by: chủ đồ án, ngày" (để trống tới khi duyệt); chuyển dòng biên bản soát lên nhãn đầu; chuyển bảng môi trường vào mục 2 |

## E. Đề xuất quy trình

| # | Vấn đề | Bằng chứng | Mức | Đề xuất |
|---|---|---|---|---|
| E-01 | `check_docs.py` không quét `schemathesis-report/` và `reviews/pm/`; luật riêng tư không bắt đường dẫn trong chuỗi JSON escape (`docs/ai-log.md` #7) và không bắt mã nguồn của hệ thống được test | A-01; `scripts/check_docs.py` dòng 90 → 100 | Nhỏ (không tính vào số phát hiện) | Thêm luật: cassette công bố không chứa trang lỗi debug (dấu hiệu `highlightedCode`, `vendor/laravel`), quét thêm `reviews/pm/`; đưa về kit ở bài học cuối đồ án |
| N-01 | Cassette còn nguyên phản hồi JSON của API (tên, mô tả sản phẩm của dữ liệu mẫu Toolshop). Chưa rõ dữ liệu mẫu có thuộc phạm vi "All rights reserved" hay không | `vcr-failures.yaml` cả hai bản; README mục "Giấy phép và nguồn" | Nghi ngờ | Cách kiểm: chủ đồ án đọc giấy phép của repo Toolshop cho dữ liệu seed; nếu thuộc phạm vi thì che thân phản hồi ngoài phần cần cho bằng chứng chữ ký. Không liên quan oracle hay số test đã chạy |

## Kiểm lại lượt 2 của các bước trước

Soát các dòng "Sửa" của phát hiện Lớn theo bảng "Xử lý sau review" của bốn biên bản; đọc lại file đích, không chạy lại test.

| Biên bản, mã | Kiểm | Kết quả |
|---|---|---|
| test-design A-01, B-01, D-01 | Q16, Q17 có ở `q-and-a.md`; Q12 viết lại theo nghiệp vụ, có định nghĩa "từ" và ngưỡng | Đã sửa |
| test-design B-02, B-03 | `test_pr6_search.py` đọc mọi trang (`all_pages`); `test_pr3_pagination.py` dùng `last_page` | Đã sửa |
| test-design D-02 | `fuzz-plan.md` dòng 44: luật "thuộc tính đỏ trên sprint5 thì mở câu hỏi, không sửa oracle" | Đã sửa |
| test-impl A-01 | `expected_result` của TC-011 khớp Q12, Q16 (chuỗi con, đầu từ ≥ 3 ký tự, không từ nối, gồm sản phẩm cho thuê, đọc mọi trang) | Đã sửa |
| executor D-01, D-02 | Hồ sơ `run-20261225T043259Z.json` không còn khối `Explanation`; triage, RTM, `diff-versions.md` theo lần mới | Đã sửa |
| defects A-01, A-02 | BUG-03 có `repro-manual.txt` hai bản; BUG-05 "cả hai" ở `defects.md` và `triage.md` | Đã sửa |
| defects D-01, D-02 | BUG-11 High; kế hoạch v1.1 mục 5.1; `docs/ai-log.md` #6 và báo cáo mục 5 ghi giới hạn RTM | Đã sửa; sai lệch kế hoạch chưa nêu ở báo cáo (B-01) |

Không còn phát hiện Lớn nào của bước trước chưa sửa; file đã qua cổng không phải mở lại cổng vì các sửa ở trên.

## Việc cần làm trước khi sang bước sau (xếp theo mức độ)

1. Lớn, orchestrator: A-01 che trang lỗi debug trong cassette của lần chính thức, có test đơn vị, ghi ở triage và báo cáo; sửa trước khi chủ đồ án tạo repo công khai.
2. Lớn, orchestrator: B-01 thêm đánh giá tiêu chí kết thúc (nhóm 1 Không đạt cho tới khi có ngày xác nhận cổng) và hai sai lệch so với kế hoạch vào báo cáo.
3. Lớn, orchestrator: C-01 điền người quyết, ngày cho sáu dòng HITL #3 ở `triage.md`.
4. Nhỏ, orchestrator: B-02, B-03, C-02 → C-05, D-01 (sửa tài liệu, không đổi kết quả).
5. Chủ đồ án: ngày xác nhận bốn cổng ủy quyền; quyết N-01 (dữ liệu mẫu trong cassette).

Sau khi sửa ba điểm Lớn, theo luật lượt 2 cần lượt kiểm lại cho A-01, B-01, C-01 trước commit và trước khi trình chủ đồ án duyệt công bố.

## Xử lý sau review

| # | Xử lý | Ghi chú |
|---|---|---|
| A-01 | Sửa | `tools/strip_debug_pages.py` thay thân trang lỗi debug (1 ở with-bugs, 4 ở sprint5) bằng dòng ghi chú kích thước; đặt ngoài `scripts/` để không đổi mã băm code của lần chính thức; `repro.py` BUG-03 vẫn 2/2; ghi ở báo cáo mục 6, README, CLAUDE.md, kế hoạch mục 11. Test đơn vị không thêm: công cụ nằm ngoài code mẫu, kiểm bằng grep dưới đây |
| B-01 | Sửa | Báo cáo thêm bảng "Tiêu chí kết thúc" (nhóm 1 Không đạt cho tới khi xác nhận cổng; nhóm 2 Không đạt), mục "Rủi ro và bug còn mở", hai thay đổi so với kế hoạch |
| C-01 | Sửa | Sáu dòng HITL #3 có "orchestrator (ủy quyền HITL #3), 2026-12-25", bảng đóng đủ cột |
| B-02 | Sửa | Báo cáo trỏ đủ 38 chữ ký sprint5 (operation chung ở `diff-versions.md`, phần còn lại liệt kê, danh sách đủ ở hồ sơ) |
| B-03 | Ghi sai lệch | Báo cáo mục 6 "Luật lượt 2"; mục "Orchestrator tự kiểm" dưới đây cho lượt 2 của review cuối; dòng N-01, N-02 trống ở `review-defects.md` đã gỡ |
| C-02 | Sửa | Thời gian fuzz 33,2 và 42,8 giây theo hồ sơ `run-20261225T043259Z` |
| C-03 | Sửa | Bộ gỡ sau review cuối (`stack.py down`), câu báo cáo ghi theo |
| C-04 | Sửa | Kế hoạch ghi phiên bản 1.1 |
| C-05 | Sửa | README: thuộc tính và NC của sprint5 xanh, fuzz sprint5 là đối chiếu có 5xx |
| D-01 | Sửa | Mở đầu báo cáo có Reviewed by, Approved by (chủ đồ án, chưa duyệt) |
| N-01 | Chuyển chủ đồ án | Dữ liệu mẫu trong cassette: ghi ở README, báo cáo mục 6, "Cần người dùng quyết" |

## Orchestrator tự kiểm

- A-01: `grep -c "Controller.php|function |DOCTYPE"` trên hai `vcr-failures.yaml`: schemathesis-report/toolshop-catalog-cart/sprint5/vcr-failures.yaml:0 schemathesis-report/toolshop-catalog-cart/with-bugs/vcr-failures.yaml:0 (0 ở cả hai); `compare_draft.py` vẫn khớp lần chính thức (31 test, 79 chữ ký), `build_rtm.py` không đổi `rtm.md`.
- C-01: 15 dòng của bảng "Quyết định HITL #3" có người quyết, ngày (đủ 15 dòng).
- B-01: báo cáo có mục "Tiêu chí kết thúc", "Rủi ro và bug còn mở"; `check_docs.py` 0 lỗi 0 cảnh báo.

## Theo dõi sau xác nhận của chủ đồ án (2026-12-25)

Orchestrator ghi sau khi chủ đồ án xác nhận; phát hiện và kết luận gốc ở trên giữ nguyên.

| Mục | Trạng thái lúc soát | Sau xác nhận | Bằng chứng |
|---|---|---|---|
| CK-FINAL-01 | Không đạt | Đạt: bốn cổng có ngày xác nhận 2026-12-25; mã nguồn Toolshop đã gỡ khỏi cassette (A-01) | `q-and-a.md` bảng "Cổng ủy quyền"; báo cáo mục 6 "Tiêu chí kết thúc" |
| CK-FINAL-03 | Không đạt | Đạt: trang lỗi debug đã gỡ (A-01); dữ liệu mẫu còn lại được chủ đồ án quyết giữ (N-01) | `tools/strip_debug_pages.py`; báo cáo mục 6 "Cassette công bố" |
| CK-FINAL-06 | Không đạt | Đạt: cột "Ngày xác nhận của chủ đồ án" điền 2026-12-25 cả bốn dòng | `q-and-a.md` bảng "Cổng ủy quyền" |
| Định nghĩa xong: cổng ủy quyền có ngày xác nhận | Không đạt | Đạt | như CK-FINAL-06 |
| N-01 | Chuyển chủ đồ án | Đóng: chủ đồ án quyết giữ dữ liệu mẫu (tên sản phẩm, hãng) trong cassette công bố; mã nguồn Toolshop đã gỡ bằng `tools/strip_debug_pages.py` | README "Giấy phép và nguồn"; kế hoạch mục 11 |
| Việc 5 (chủ đồ án) | Mở | Đóng: bốn cổng xác nhận, N-01 đã quyết | như trên |

- Chủ đồ án cũng duyệt kế hoạch test bản 1.1 và 11 bug cùng severity, priority; chấp nhận rủi ro tồn dư (Q17 chưa đo đủ, giỏ hàng chỉ trên sprint5).
- Không có quyết định nào bị đảo: không sửa code, test, hồ sơ lần chính thức; `rtm.md` sinh lại không đổi.
