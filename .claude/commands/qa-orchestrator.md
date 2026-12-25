# qa-orchestrator

Lệnh điều phối pipeline fuzz API và kiểm thử dựa trên thuộc tính của một feature: gọi agent theo thẻ bước và qa-reviewer, dừng ở cổng của người.

- **Dùng khi**: `/qa-orchestrator <feature>`, feature của topic api-fuzzing-schemathesis
- **Pipeline**: `docs/qa-kit/pipeline-api-fuzzing-schemathesis.md`, `[0a]` → `[9]`; giao thức: `pipeline-principles-core.md` mục 12
- **Khi lệch**: `rules-*` → `pipeline-*` → file này → agent; file thua: `rules-core.md` mục 1
- **Nguồn**: K (viết ở v0.3, khung theo lệnh của topic api-contract-pact)

## Tóm tắt

Chạy pipeline fuzz API cho một feature trên các bản của hệ thống được test: `intake` ở `[0a]`, 5 agent theo bước (test-design, test-impl, script-gen-schemathesis, executor-schemathesis, bug-reporter), **qa-reviewer soát sau mỗi bước**, project-manager soát lúc mở đồ án (nên có khi có cổng ủy quyền, FZ-18) và cuối đợt, dừng ở HITL #0 → #3 và cổng commit / push.

Lệnh này chỉ giữ phần riêng của topic (`pipeline-principles-core.md` mục 12.7). Luật chung đọc ở core:

| Việc | Ở đâu |
|---|---|
| Gọi lệnh, tiếp nhận trước mọi request | `pipeline-principles-core.md` mục 12.1, 3.2 |
| Một bước: gọi agent, kiểm đầu ra, máy kiểm, qa-reviewer, cổng | mục 12.2; vòng soát, làm lại, lượt 2: mục 4, 4.1, 4.2 |
| Luật trước lần chạy chính thức | mục 4.3; topic: `pipeline-api-fuzzing-schemathesis.md` mục 5.2 |
| Phiếu HITL, ghi quyết định | mục 12.3; phần thêm của phiếu HITL #0: `pipeline-api-fuzzing-schemathesis.md` mục 5.1 |
| Vòng sửa testware (không có healer, về script-gen-schemathesis) | mục 12.4 |
| Trạng thái, mốc cổng, ghi chú phiên | mục 7 |
| Báo tiến độ, dừng ngoài cổng, tạm dừng | mục 12.6, 8 |

## Cách dùng

```
/qa-orchestrator <feature>                # vd: /qa-orchestrator toolshop-catalog-cart
/qa-orchestrator <feature> --from=<bước>  # intake|design|impl|script|execute|report
```

- Chưa có `qa-runs/<feature>/intake.md` mang mốc `Chốt HITL #0`: chạy `[0a]` / HITL #0 trước, không request tới hệ thống (C-47).
- Không có `--from`: suy việc tiếp theo từ bảng chạy tiếp ở `pipeline-api-fuzzing-schemathesis.md` mục 8.2 (bảng duy nhất; lệnh này không chép).

## State: `qa-runs/<feature>/.qa-state.json`

Chỉ lưu những thứ **không suy ra được từ file kết quả** (file này không commit):

```json
{ "feature": "<feature>", "kit_version": "v0.3.0-dev+75e6d7f", "hitl_pending": null, "heal_counters": {}, "last_run_id": null, "last_error": null }
```

- `hitl_pending`: `"HITL #0"` | `"HITL #1"` | `"HITL #2"` | `"HITL #3"` | `"Test lại"` | `null`.
- `heal_counters`: đếm vòng sửa testware theo `TC-xxx` (tối đa 2).
- Khuôn này trùng từng chữ với khuôn ở `docs/qa-kit/pipeline-principles-core.md` mục 7; nghĩa từng trường ở đó.
- Mốc cổng có commit: `Chốt HITL #0` ở `intake.md`; `Chốt HITL #1` ở `q-and-a.md`; `Chốt HITL #2` ở `fuzz-plan.md`; mục "Quyết định HITL #3" ở `triage.md`. Ba nhãn đầu là mốc máy đọc của `run_tests.py --official`.

## Bước

Mỗi bước: đọc thẻ bước ở `pipeline-api-fuzzing-schemathesis.md` mục 4, làm theo mục 12.2 của core.

| Bước | Agent / người làm | Tên bước review | Sau bước |
|---|---|---|---|
| `[0a]` tiếp nhận | intake (đích, bản ghim, phạm vi từng bản, tài khoản, seed, `-n`) | `intake` | HITL #0 |
| `[0]` dựng dự án | orchestrator (một lần cho repo); project-manager soát kế hoạch (review khởi động khi có cổng ủy quyền, FZ-18) | không (CK-FZ-19 soát ở lượt `test-design`) | đặc tả khớp SHA-256; hai bản healthy, đúng digest, `GET /docs` khớp; host lạ bị từ chối; lần nháp mẫu hợp lệ |
| `[1]` câu hỏi, thuộc tính nháp | test-design | `test-design` | HITL #1 (câu trả lời, thuộc tính PR-n) |
| `[2]` TC, kế hoạch fuzz, `scope.json` | test-impl | `test-impl` | HITL #2 (cấu hình, NC, ngưỡng) |
| `[3]` testware, lần nháp, triage nháp | script-gen-schemathesis | `script-gen` | luật trước lần chạy chính thức |
| `[4]` chạy chính thức, so hai bản, triage | executor-schemathesis | `executor` | HITL #3 khi có ứng viên bug, `spec-drift` hay đề xuất `noise` |
| `[5]` sửa testware | script-gen-schemathesis | `script-gen` | executor-schemathesis chạy lại |
| `[6]` bug report | bug-reporter | `defects` (cùng `[7]`) | soát cùng `[7]` |
| `[7]` RTM | orchestrator (`python scripts/build_rtm.py <feature>`) | `defects` | `[8]` |
| `[8]` review cuối | qa-reviewer | `final` | cổng commit / push (C-35) |
| `[9]` hoàn tất đợt | orchestrator, qa-reviewer, project-manager | `completion` | người duyệt duyệt báo cáo |

- **Nguyên tắc**: chỉ orchestrator gọi agent. Agent không gọi nhau, chỉ trao đổi qua file trong `qa-runs/<feature>/`.
- **Đổi file này hoặc `.claude/agents/*.md`**: cập nhật `docs/qa-kit/pipeline-api-fuzzing-schemathesis.md` trong cùng commit (C-31).

## Luật riêng của topic khi điều phối

1. Mọi request (bước 0, khám phá ở `[1]`, lần nháp ở `[3]`, `[4]`, tái hiện) chỉ tới đích trong `qa-targets.json`; script từ chối thì dừng, đặt `hitl_pending = "HITL #0"` (FZ-01).
2. Khám phá ở `[1]` chỉ đọc: đọc đặc tả đã tải, request `GET` tới đích đã duyệt; không `POST`, `PUT`, `DELETE`, không chạy Schemathesis (FZ-01).
3. Hành vi quan sát lệch đặc tả hay requirement là câu hỏi ở phiếu HITL #1, không là bug; thuộc tính chỉ chốt khi câu hỏi liên quan đã có câu trả lời (FZ-10, FZ-14).
4. Lần chạy chính thức chỉ bằng `run_tests.py --official`; nhãn cổng thiếu hay sai dạng thì script dừng, orchestrator gửi phiếu cổng còn thiếu, không tự điền nhãn (FZ-16). Cổng ủy quyền cho orchestrator: nhãn chỉ ghi sau khi file review của bước có mặt; có cổng ủy quyền mà chưa có review khởi động của project-manager thì báo người duyệt trước khi giao bước 4 và ghi lý do nếu bỏ (FZ-18, Khuyến nghị).
5. Lần chạy `run-error` hay `invalid-env`: không chấm, tạm dừng, dựng lại bộ (`python scripts/stack.py down`, `up`, `seed`) rồi chạy lần mới; không sửa file kết quả (FZ-04, FZ-16).
6. Mỗi NC phải đỏ đúng chỗ và mọi chữ ký của lần chạy vai `triage` phải có dòng triage nháp ở lần nháp trước lần chính thức; không đạt thì script-gen-schemathesis sửa trong bước 3 (tối đa 2 lần nháp mỗi TC), luật mục 5.2 chưa cho chạy chính thức. Bước 5 chỉ dành cho TC `test-issue` của lần chính thức (FZ-13, FZ-14).
7. Phiếu HITL #3 gồm: ứng viên bug (chữ ký hay PR, bản, id ca, mã lần chạy), câu hỏi `spec-drift`, đề xuất `noise` kèm lý do, đề xuất severity theo C-16 (FZ-14, FZ-17).
8. Đề xuất đổi phạm vi, oracle, cấu hình hay loại trừ check chỉ là câu hỏi cho người duyệt; agent không sửa `fuzz-plan.md`, `scope.json`, `test-cases.csv` đã duyệt (C-48).

## Lệnh của topic

| Việc | Lệnh | Ai chạy |
|---|---|---|
| Máy kiểm tài liệu, trước mỗi lượt qa-reviewer | `python scripts/check_docs.py` | orchestrator |
| Máy kiểm fuzz | `python scripts/check_fuzz.py` | agent của bước, orchestrator |
| Tải, kiểm đặc tả | `python scripts/fetch_sources.py` | orchestrator (bước 0, đổi nguồn) |
| Dựng, seed, gỡ bộ | `python scripts/stack.py up [--version=…] \| seed \| down \| status` | orchestrator (bước 0, khi executor-schemathesis báo) |
| Lần chạy chính thức | `python scripts/run_tests.py <feature> --official` | chỉ executor-schemathesis |
| Chạy nháp | `python scripts/run_tests.py <feature> --draft [--part=…] [--version=…]` (ra `test-results/fuzz-draft/<feature>/run-<UTC>.json`; `--part`, `--version` chỉ cho nháp) | script-gen-schemathesis, qa-reviewer |
| So hai bản | `python scripts/diff_versions.py <feature>` | executor-schemathesis |
| RTM | `python scripts/build_rtm.py <feature>` | orchestrator |
| Tái hiện bug | `python scripts/repro.py <feature> <BUG-nn\|id ca> [--times=N]` | bug-reporter |
| Dọn môi trường sau đợt | `python scripts/stack.py down` | orchestrator |

- Lệnh Python chạy bằng Python của `.venv` (`docs/qa-kit/tooling-api-fuzzing-schemathesis.md` mục 3).
- Trước khi nén ngữ cảnh hay chuyển phiên: ghi `qa-runs/<feature>/session-notes.md` theo core mục 7.

## Nguồn

- Khung: `commands/qa-orchestrator-api-contract-pact.md` của kit (khuôn trạng thái, bảng việc trỏ core, bảng bước), hướng dẫn PM v0.2 mục 3.2 (lệnh mỏng theo topic); quyết định chủ kit 24, 30, 47.
- Luật riêng của topic: `pipeline-api-fuzzing-schemathesis.md` mục 4, 5; quy tắc FZ-01, FZ-04, FZ-10, FZ-13, FZ-14, FZ-16 → FZ-18.
- Luật 4 (dạng ủy quyền, nhãn sau review): bài học đồ án D (`sources-core.md` mục 2.14), hiệu lực Khuyến nghị; review khởi động khi ủy quyền: C bài học 12 (`sources-core.md` mục 2.16), hiệu lực Khuyến nghị.
