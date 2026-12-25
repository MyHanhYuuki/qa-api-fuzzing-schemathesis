# Khung triage của đồ án fuzz (template-triage-api-fuzzing-schemathesis)

Khung `qa-runs/<feature>/triage.md`: lần chạy, bảng chữ ký máy đọc, thuộc tính, đối chứng âm, quyết định HITL #3, sửa testware.

- **Ai viết**: script-gen-schemathesis (triage nháp, bước 3; mục "Sửa testware", bước 5); executor-schemathesis (mục của lần chính thức, bước 4)
- **Ai duyệt**: QA lead và người duyệt requirement ở HITL #3
- **Ai đọc**: bug-reporter, `check_fuzz.py`, `check_docs.py`, `build_rtm.py`, qa-reviewer
- **Mốc máy đọc**: bảng đầu tiên có đủ cột của bảng chữ ký; mục "Quyết định HITL #3"

## Cách dùng

- Một dòng mỗi chữ ký trong phạm vi triage: lần chạy Schemathesis vai `triage`, trừ operation ở `survey_operations` ([pipeline-api-fuzzing-schemathesis.md](pipeline-api-fuzzing-schemathesis.md) mục 6.1); chữ ký ghi đúng dạng `ST<mã> METHOD /path` của báo cáo; `Stateful tests` triage theo chuỗi bước, ghi id ca ở cột "Id ca".
- `Loại` là một trong `real-bug`, `spec-drift`, `test-issue`, `noise`, `duplicate` ([pipeline-api-fuzzing-schemathesis.md](pipeline-api-fuzzing-schemathesis.md) mục 6.3); `Bản` là một trong `with-bugs`, `sprint5`, `chỉ with-bugs`, `chỉ sprint5`, `cả hai`, `không so được` (cột lấy từ `diff_versions.py` khi so được).
- `spec-drift` trỏ câu hỏi `Qn`; `noise` trỏ quyết định ở mục "Quyết định HITL #3"; `duplicate` trỏ chữ ký đại diện ở cột "Liên kết".
- Triage nháp viết ở lần nháp; lần chính thức chỉ thêm chữ ký mới và kết quả, không sửa dòng đã duyệt (sửa thì ghi lý do).
- Trần 25 nhóm triage chi tiết; phần còn lại liệt kê ở cuối bảng, vẫn đủ cột.
- Chữ ký của lần chạy vai `reference` và của operation khảo sát không cần dòng ở bảng chữ ký: hồ sơ lần chạy và `diff-versions.md` đã ghi, báo cáo hoàn tất liệt kê như bằng chứng đối chiếu, khảo sát. Ứng viên `real-bug` trong số đó thì đồ án có thể thêm dòng và đưa ra HITL #3.

## Khung

````markdown
# Triage: <feature>

Phân loại phát hiện của các lần chạy feature `<feature>`.

- **Lần chạy gần nhất**: <run-UTC, kết cục, mã thoát>
- **Cấu hình**: <seed, -n, digest ảnh Schemathesis, SHA-256 đặc tả từng bản>

## 1. Lần chạy

| Lần chạy | Loại (nháp / chính thức) | Bản | Kết cục | Operation chọn / thử | Số ca | Chữ ký | Chữ ký mới so với nháp |
|---|---|---|---|---|---|---|---|
| <run-UTC> | <nháp / chính thức> | <bản> | <kết cục> | <n / n> | <n> | <n> | <n> |

## 2. Chữ ký

| Chữ ký | Bản | Loại | Id ca | Lý do | Liên kết |
|---|---|---|---|---|---|
| `ST<mã> METHOD /path` | <bản> | <loại> | <id ca VCR> | <dấu hiệu, vì sao xếp loại này> | <BUG-nn / Qn / chữ ký đại diện> |

## 3. Thuộc tính và đối chứng âm

| Mã | Bản | Kết quả | Ví dụ thu nhỏ / tập chữ ký | Ghi chú |
|---|---|---|---|---|
| PR-<n> | <bản> | <xanh / đỏ / skip: không kết luận> | <ví dụ, id đã chuẩn hoá> | |
| NC-<n> | <bản> | <đỏ đúng chỗ / xanh / đỏ sai chỗ> | <hiệu tập chữ ký hay ví dụ> | |

## 4. Quyết định HITL #3

| Chữ ký hay mã | Quyết định | Severity | Người quyết, ngày |
|---|---|---|---|

## 5. Sửa testware

| Ngày | TC | Nguyên nhân | Thay đổi | Lần nháp xác nhận |
|---|---|---|---|---|
````

## Ví dụ (Toolshop)

Dòng minh họa từ lần thăm dò; loại là đề xuất, đồ án xếp lại sau câu trả lời của người duyệt.

| Chữ ký | Bản | Loại | Id ca | Lý do | Liên kết |
|---|---|---|---|---|---|
| `ST101 GET /products` | cả hai | real-bug | (id ở cassette của đồ án) | `between=&sort=0` trả 500; câu trả lời `Qn` đã chốt tham số rỗng phải bị từ chối bằng 4xx | BUG-nn |
| `ST108 POST /brands` | cả hai | spec-drift | | 409 với slug trùng, thân khớp nhiều nhánh `oneOf` của đặc tả | Qn |
| `ST204 TRACE /brands` | cả hai | noise | | 405 không có `Allow`; requirement không đòi | Quyết định HITL #3 |

## Nguồn

- Cột và loại: hợp đồng với code mẫu (`check_docs.py`, `check_fuzz.py`; [tooling-api-fuzzing-schemathesis.md](tooling-api-fuzzing-schemathesis.md) mục 5); loại theo kế hoạch đồ án và lần thăm dò của topic 2026-12-24 (K).
- Mục "Quyết định HITL #3", "Sửa testware": theo `triage.md` của topic `api-contract-pact`.
