# Checklist riêng của qa-reviewer cho fuzz API (checklist-api-fuzzing-schemathesis)

Họ checklist `CK-FZ` mà qa-reviewer đọc sau họ chung khi soát một feature fuzz API và kiểm thử dựa trên thuộc tính; mỗi mục trỏ quy tắc `FZ-nn`.

- **Họ**: `CK-FZ-01` → `CK-FZ-21`
- **Đọc sau**: họ chung ở agent qa-reviewer
- **Dùng ở bước**: `[1]` (gồm CK-FZ-19 cho đầu ra của `[0a]`, `[0]`), `[2]`, `[3]`, `[4]`, `[6]` + `[7]`, `[8]`
- **Quy tắc**: [rules-api-fuzzing-schemathesis.md](rules-api-fuzzing-schemathesis.md)

## Quy ước

- Mỗi mục một dòng `- [ ] **CK-FZ-nn** …`, mã theo luật số ở [doc-standard-core.md](doc-standard-core.md) mục 9; mục bỏ giữ mã, thêm "(đã bỏ ở vX.Y, lý do)".
- Mức phát hiện theo [pipeline-principles-core.md](pipeline-principles-core.md) mục 4.2; mục gắn với quy tắc Bắt buộc mà không đạt là ít nhất Lớn.
- Topic không có topic nền: các dòng trích mã `PW-` trong họ chung của qa-reviewer không áp ở topic này.
- Một họ `CK-FZ` chia theo mục, không tách họ theo bước (như họ `CK-CDC`).

## 1. Lệnh của reviewer ở topic này

| Việc | Lệnh | Ghi chú |
|---|---|---|
| Máy kiểm tài liệu, máy kiểm fuzz | `python scripts/check_docs.py`, `python scripts/check_fuzz.py [<run-dir>…]` | Chạy trước lượt soát; luật ở [tooling-api-fuzzing-schemathesis.md](tooling-api-fuzzing-schemathesis.md) mục 4 |
| Test đơn vị của script | `python -m pytest` (`pytest.ini` trỏ `tests/unit/`) | Ca đỏ `FG-nn` cho mỗi cách báo đạt sai ([pipeline-api-fuzzing-schemathesis.md](pipeline-api-fuzzing-schemathesis.md) mục 6.4) |
| Chạy lại để kiểm chứng | `python scripts/run_tests.py <feature> --draft [--part=…] [--version=…]` | Không thay lần chính thức |
| So nháp / chính thức, so hai bản | `python scripts/compare_draft.py <feature>`, `python scripts/diff_versions.py <feature>` | So theo chữ ký và test id |
| Xem báo cáo | `schemathesis-report/<feature>/<bản>/report.json`, `junit.xml` của lần chính thức | Chỉ đọc; cassette đã che |

## 2. Phạm vi, thuộc tính, cấu hình (bước `[1]`, `[2]`)

- [ ] **CK-FZ-01** `spec-review.md` liệt kê operation trong phạm vi theo từng bản (`METHOD /path`, có `security` hay không), khớp danh sách đã duyệt ở HITL #0; operation chỉ có ở một bản ghi rõ "không có đối chiếu" (FZ-06, FZ-15)
- [ ] **CK-FZ-02** Mọi lệch giữa đặc tả, requirement và hành vi quan sát là câu hỏi `Qn` có câu trả lời trước HITL #1; hai câu hỏi giỏ hàng (cộng dồn, cách tính và làm tròn tổng tiền) và câu hỏi vai của tài khoản fuzz đã có câu trả lời (FZ-10, FZ-14; C-09)
- [ ] **CK-FZ-03** Bảng phủ operation × loại kiểm (5xx, mã trạng thái, schema phản hồi, dữ liệu sai bị từ chối, dữ liệu đúng được nhận, xác thực, thuộc tính) có mặt; ô ngoài phạm vi ghi lý do; route ngoài đặc tả đáng ngờ ở "Ứng viên bug ngoài phạm vi" (quyết định chủ kit 36)
- [ ] **CK-FZ-04** Mỗi operation trong phạm vi và mỗi `PR-n` có ≥ 1 TC; cột `part` khớp phần của `run_tests.py`
- [ ] **CK-FZ-05** `scope.json`: một tham số lọc; tập operation bằng danh sách đã duyệt; operation dự kiến chỉ nhận 404 (id ULID) có cách xử lý ghi ở `fuzz-plan.md` (cấp dữ liệu hay loại khỏi phạm vi kèm lý do) (FZ-06, FZ-09)
- [ ] **CK-FZ-06** Mọi thuộc tính `PR-n` đã khai có oracle trỏ AC hay `Qn`, không trỏ kết quả chạy; mô hình PR-5 viết theo câu trả lời; mỗi thuộc tính khai đúng bản (bộ mẫu: PR-1, PR-2 with-bugs; PR-5 chỉ sprint5, bản có giỏ hàng) (FZ-10, FZ-12)
- [ ] **CK-FZ-07** NC-1 → NC-4 có trong `fuzz-plan.md`: NC Schemathesis ghi tập chữ ký mong đợi của hiệu tập (phá − đối chứng); NC thuộc tính ghi ví dụ thu nhỏ hay chuỗi mong đợi; proxy NC-2 loại path chữ cố định cùng cấp (FZ-13)
- [ ] **CK-FZ-08** Cấu hình đã duyệt: seed, `-n`, `--checks all` (loại trừ có quyết định), đủ bốn pha, `--workers 1`, ngưỡng FG-05 có số, settings `official` của Hypothesis (gồm `stateful_step_count`); không `--baseline`, không `--max-time` (FZ-07, FZ-08, FZ-11)

## 3. Đích, môi trường, nguồn (đầu ra bước `[0a]`, `[0]`; soát ở lượt bước `[1]`)

- [ ] **CK-FZ-19** Mọi đích trong `qa-targets.json` là loopback, không tên dịch vụ Docker; cổng compose chỉ `127.0.0.1`, CSDL không mở cổng; mọi ảnh (gồm Schemathesis) có tag số bản và digest; ảnh web arm64 đã thay bằng nginx chính thức; `sut/sources.json` có URL theo commit và SHA-256; `GET /docs` khớp; không file tải về nào được commit; giấy phép hệ thống mẫu được tôn trọng (FZ-01 → FZ-03)

## 4. Code test (bước `[3]`)

- [ ] **CK-FZ-09** Lệnh Schemathesis do script dựng từ `scope.json`; không chỗ nào truyền tham số Schemathesis tự do; báo cáo `json`, `junit`, `vcr` vào thư mục mới rỗng (FZ-07, FZ-16)
- [ ] **CK-FZ-10** `check_fuzz.py` 0 lỗi trên lần nháp; `command` của báo cáo khớp lệnh mong đợi; tập operation chọn bằng tập phạm vi; seed, `-n`, pha đúng `scope.json`; không `--baseline` (FZ-06 → FZ-08)
- [ ] **CK-FZ-11** Hook xác thực đọc tài khoản từ biến môi trường, `refresh_interval` nhỏ hơn `expires_in` của bản ngắn nhất, in dòng `[auth] token ok`; không token trên dòng lệnh hay trong file (FZ-05)
- [ ] **CK-FZ-12** Test thuộc tính chạy dưới profile `official` (`derandomize=True`, `database=None`), gọi API qua đích của `qa-targets.json`, stdout UTF-8; test bị skip làm lần chạy `incomplete` (FZ-11, FZ-12)
- [ ] **CK-FZ-13** NC chạy tiến trình con, seed lại, lần đối chứng và lần phá cùng seed; sửa bản sao tạm của đặc tả; proxy NC-2 không mở cổng ra máy và được gỡ kể cả khi lỗi; lần nháp cho thấy mỗi NC đỏ đúng chỗ (FZ-13)
- [ ] **CK-FZ-14** Seed (gồm xoá cache) chạy ngay trước mỗi phần và mỗi NC; thời điểm seed ghi trong hồ sơ (FZ-04)
- [ ] **CK-FZ-15** Lần nháp có triage nháp: mọi chữ ký trong phạm vi triage (lần chạy vai `triage`, trừ operation khảo sát) có một dòng đủ cột; chữ ký của lần chạy `reference` và khảo sát không bắt buộc có dòng; không chữ ký nào xếp `real-bug` hay `noise` khi chưa có câu trả lời cần thiết (FZ-14)

## 5. Lần chạy chính thức, triage, RTM (bước `[4]`, `[6]` + `[7]`, `[8]`)

- [ ] **CK-FZ-16** Lần chính thức: nhãn cổng đủ, cây sạch (SHA commit ghi lại), digest đúng, CSDL vừa seed, báo cáo mới; thứ tự cố định; một lần, không chạy lại để lấy lần đẹp; kết cục đọc từ hồ sơ, không từ mã thoát của Schemathesis (FZ-04, FZ-16)
- [ ] **CK-FZ-17** `triage.md` đủ cột bắt buộc; loại đúng dấu hiệu; `spec-drift` có câu hỏi; `noise` có quyết định HITL #3; `duplicate` trỏ chữ ký đại diện; cột "bản" từ `diff_versions.py` và được gọi là bằng chứng phụ (FZ-14, FZ-15)
- [ ] **CK-FZ-18** Có cổng ủy quyền thì review khởi động của project-manager có mặt, có ngày trước lần chính thức và đã soát quyết định ủy quyền, hay lý do bỏ đã ghi; quy tắc Khuyến nghị nên thiếu là Nhỏ (FZ-18)
- [ ] **CK-FZ-21** RTM sinh bằng `build_rtm.py`; TC chỉ "đạt" ở lần chính thức hợp lệ của code hiện tại, TC của operation cần NC liên quan đã đỏ ở cùng lần; `schemathesis-report/` commit chỉ của lần chính thức (C-05, C-15)

## 6. Bug (bước `[6]`)

- [ ] **CK-FZ-20** Bug ghi chữ ký, id ca, bản, digest, SHA-256 đặc tả, seed; `curl` từ `repro.py` nhắm `127.0.0.1`, token qua biến, tái hiện ≥ 2 lần; thân phản hồi đã che token; thuộc tính đỏ có ví dụ thu nhỏ; severity theo C-16 (FZ-17, FZ-05)

## Nguồn

- Họ và cách chia theo mục: [doc-standard-core.md](doc-standard-core.md) mục 9 (G-13), theo `checklist-api-contract-pact.md` của kit.
- Mục: quy tắc `FZ-01` → `FZ-18` ([rules-api-fuzzing-schemathesis.md](rules-api-fuzzing-schemathesis.md)); quyết định chủ kit 36, 47; lần thăm dò của topic 2026-12-24 (K).
