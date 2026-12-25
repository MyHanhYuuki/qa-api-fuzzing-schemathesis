# Khung kế hoạch fuzz (template-fuzz-plan-api-fuzzing-schemathesis)

Khung `qa-runs/<feature>/fuzz-plan.md`: phạm vi từng bản, cấu hình Schemathesis, thuộc tính, đối chứng âm, so hai bản.

- **Ai viết**: test-design (mục 1 → 3 nháp, bước 1); test-impl (đủ mọi mục, bước 2; cùng `fuzz/scope.json`)
- **Ai duyệt**: người duyệt requirement ở HITL #1 (thuộc tính, quy tắc nghiệp vụ); QA lead ở HITL #2 (cả file)
- **Ai đọc**: script-gen-schemathesis, executor-schemathesis, bug-reporter, qa-reviewer
- **Mốc máy đọc**: nhãn `Chốt HITL #2` ở đầu file ([tooling-api-fuzzing-schemathesis.md](tooling-api-fuzzing-schemathesis.md) mục 5)

## Cách dùng

- Một file mỗi feature; mã `PR-n`, `FR-nn` (một lần chạy Schemathesis trên một bản), `NC-n` dùng trong cột `fuzz_ref` của `test-cases.csv`; nhiều mã ngăn bằng `;`.
- Mục 1, 2 và `fuzz/scope.json` nói cùng một điều: file này cho người đọc, `scope.json` cho script; sửa một bên thì sửa bên kia cùng commit (FZ-07).
- Mỗi thuộc tính ghi oracle trỏ AC hay `Qn`; quy tắc chưa có câu trả lời thì trỏ câu hỏi, thuộc tính chỉ chốt khi `Qn` đã có câu trả lời (FZ-10).
- Mỗi NC ghi chỗ phải đỏ đủ chi tiết để máy so: tập chữ ký của hiệu tập (phá − đối chứng) cho NC Schemathesis, ví dụ thu nhỏ hay chuỗi mong đợi cho NC thuộc tính (FZ-13).
- Mục 7 tách quan sát ngoài phạm vi khỏi phần cải tiến của báo cáo hoàn tất: báo cáo chép bảng này vào mục 10 của [template-test-completion-report-core.md](template-test-completion-report-core.md).
- Sửa sau HITL #2 thì ghi lý do ở mục "Lịch sử thay đổi" và mở HITL #2 thu nhỏ ([pipeline-principles-core.md](pipeline-principles-core.md) mục 3.1).

## Khung

````markdown
# Kế hoạch fuzz: <feature>

Phạm vi, cấu hình Schemathesis, thuộc tính, đối chứng âm và so hai bản của feature `<feature>`.

- **Chốt HITL #2**: <YYYY-MM-DD, người duyệt>
- **Hệ thống**: <repo, release, commit; ảnh và digest ở setup-env>
- **Đặc tả**: <file từng bản, commit, SHA-256>
- **Câu hỏi liên quan**: <Qn, …>

## 1. Phạm vi từng bản

| Bản | Vai (`triage` / `reference`) | Bộ lọc (một loại) | Số operation | Operation khảo sát | Lý do |
|---|---|---|---|---|---|
| <bản> | <vai> | <biểu thức hay danh sách include-name> | <n> | <danh sách hay trống> | <vì sao> |

Danh sách operation (`METHOD /path`) từng bản: <liệt kê hay trỏ `fuzz/scope.json`>.

## 2. Cấu hình Schemathesis

| FR | Bản | Tài khoản (vai) | Seed | `-n` | Pha | Check, loại trừ (quyết định) | Ngưỡng số ca (FG-05) | TC |
|---|---|---|---|---|---|---|---|---|
| FR-<nn> | <bản> | <vai> | <seed> | <n> | examples, coverage, fuzzing, stateful | all; <loại trừ: check, Qn> | <số> | <TC-xxx> |

- Operation dự kiến chỉ nhận 4xx (id không đoán được, thiếu dữ liệu) và cách xử lý: <cấp dữ liệu / vai reference / khảo sát / loại khỏi phạm vi> (FZ-09).

## 3. Thuộc tính

| PR | Thuộc tính | Oracle (AC, Qn) | Bản | Chiến lược sinh | Settings (`max_examples`, `stateful_step_count`) | TC |
|---|---|---|---|---|---|---|
| PR-<n> | <mệnh đề> | <AC-n; Qn> | <with-bugs / sprint5 / both> | <miền đầu vào; cỡ không gian> | <số> | <TC-xxx> |

- Mô hình tham chiếu của state machine: <quy tắc, theo câu trả lời Qn>.

## 4. Đối chứng âm

| NC | Phá gì | Phải thấy (tập chữ ký hay ví dụ thu nhỏ) | Bản | TC |
|---|---|---|---|---|
| NC-<n> | <bản sao tạm của đặc tả / proxy / oracle đảo / mô hình sai> | <tập chữ ký đúng bằng; ví dụ> | <bản> | <TC-xxx> |

## 5. So hai bản

- Giao operation: <số, danh sách hay trỏ>; operation chỉ có ở một bản: <danh sách> (không có đối chiếu).
- Kết quả là bằng chứng phụ, ghi ở cột "Bản" của triage (FZ-15).

## 6. Giới hạn đã biết

- <operation chưa kiểm được, phần chỉ chạy trên một bản, không gian đầu vào nhỏ, câu hỏi còn mở>

## 7. Ứng viên bug ngoài phạm vi

| Quan sát | Vì sao ngoài phạm vi | Đợt / topic nên nhận |
|---|---|---|
| <O-xx: route ngoài đặc tả, operation ngoài danh sách> | <không thuộc phạm vi đã duyệt> | <đợt sau, topic `security-web-api` …> |

## Lịch sử thay đổi

| Ngày | Thay đổi | Lý do | Cổng |
|---|---|---|---|
````

## Ví dụ (Toolshop)

Trích từ lần thăm dò để minh họa cách điền; giá trị là đề xuất, đồ án chốt lại ở HITL #0, #2.

| FR | Bản | Tài khoản (vai) | Seed | `-n` | Pha | Check, loại trừ (quyết định) | Ngưỡng số ca (FG-05) | TC |
|---|---|---|---|---|---|---|---|---|
| FR-01 | with-bugs | quản trị | 42 | 50 | examples, coverage, fuzzing, stateful | all; chưa loại trừ | 400 (20 × 20 operation) | TC-xxx |
| FR-02 | sprint5 | quản trị | 42 | 50 | như trên | all; chưa loại trừ | theo số operation của sprint5 | TC-xxx |

- PR-5: chỉ sprint5; mô hình "thêm cùng sản phẩm thì cộng dồn" theo hành vi quan sát, đồ án chốt bằng câu trả lời trước khi viết; `stateful_step_count` nhỏ hơn mặc định 50 để lần nháp ngắn, cùng giá trị ở mọi lần.
- NC-2: tập mong đợi `{ST101 GET /brands/{brandId}}`; proxy loại `/brands/search`.

## Nguồn

- Khung theo `template-contract-plan-api-contract-pact.md` của kit (một file mỗi feature, nhãn cổng máy đọc, mục ứng viên bug ngoài phạm vi).
- Cấu hình, NC, ví dụ: lần thăm dò của topic 2026-12-24 (K); quyết định chủ kit 47.
- Mã `FR-nn` và khoá của `scope.json`: hợp đồng với code mẫu ([tooling-api-fuzzing-schemathesis.md](tooling-api-fuzzing-schemathesis.md) mục 5).
