# CLAUDE.md: qa-api-fuzzing-schemathesis

Đồ án fuzz REST API theo đặc tả OpenAPI bằng Schemathesis và kiểm thử dựa trên thuộc tính bằng Hypothesis, trên hai bản Toolshop chạy cục bộ, với pipeline AI agent.

- **Phiên bản kit**: v0.3.0-dev+75e6d7f
- **Topic**: `api-fuzzing-schemathesis`
- **Bản công khai để tham khảo**: Toolshop, [testsmith-io/practice-software-testing](https://github.com/testsmith-io/practice-software-testing) release 2.5 (commit `9e7736c3`); giấy phép "All rights reserved"
- **Môi trường chạy test**: `http://127.0.0.1:8091` (`sprint5-with-bugs`), `http://127.0.0.1:8092` (`sprint5`), bộ riêng trên máy test bằng ảnh Docker ghim digest; khác bản công khai vì giấy phép không cho host và fuzz ghi, xoá dữ liệu
- **Người duyệt**: chủ đồ án; cổng HITL ủy quyền cho orchestrator theo bảng "Cổng ủy quyền" của `qa-runs/<feature>/q-and-a.md`

## Đọc trước

1. `CLAUDE.md` này.
2. `docs/qa-kit/rules-core.md`, rồi `docs/qa-kit/rules-api-fuzzing-schemathesis.md`.
3. `docs/qa-kit/pipeline-principles-core.md`, rồi `docs/qa-kit/pipeline-api-fuzzing-schemathesis.md`.
4. `docs/qa-kit/lessons-learned-core.md`, rồi `docs/qa-kit/lessons-learned-api-fuzzing-schemathesis.md`.
5. `docs/qa-kit/doc-standard-core.md`.
6. Khi cần: `tooling-api-fuzzing-schemathesis.md`, `glossary-*`, `template-*`, `sources-core.md` trong `docs/qa-kit/`; chưa biết file nào ở đâu: bản đồ `docs/qa-kit/README.md`, rồi `readme-*.md` của nhóm cần tra.

Hai file nói khác nhau: theo thứ tự hiệu lực ở `docs/qa-kit/rules-core.md` mục 1 (rules, rồi pipeline, rồi orchestrator, rồi agent).

## Cấu trúc

- Tài liệu kit: `docs/qa-kit/` (bản đồ: `docs/qa-kit/README.md`)
- Agent và lệnh: `.claude/agents/`, `.claude/commands/qa-orchestrator.md`
- Kết quả của feature: `qa-runs/<feature>/` (intake, requirement, spec-review, fuzz-plan, test-cases, triage, defects, rtm, reviews, run-results, evidence)
- Báo cáo Schemathesis của lần chính thức (đã che token): `schemathesis-report/<feature>/<bản>/`
- Code test: `tests/properties/<feature>/`, `tests/negative-controls/<feature>/`; phạm vi và cấu hình fuzz: `fuzz/scope.json`; hook xác thực: `fuzz/hooks.py`
- Script: `scripts/` (nguồn, bộ, chạy, máy kiểm, so sánh, RTM, tái hiện, che token); `tools/strip_debug_pages.py` gỡ trang lỗi debug khỏi cassette công bố, chạy sau mỗi lần chính thức (ngoài `scripts/` để không đổi mã băm code của lần chạy)
- Kế hoạch test: `docs/ke-hoach-kiem-thu.md`; nhật ký dùng AI: `docs/ai-log.md`; báo cáo hoàn tất: `docs/bao-cao-hoan-tat.md`

## Lệnh

Lệnh `python` là Python của `.venv` (`.venv\Scripts\python.exe` trên Windows); tài khoản chỉ gõ ở dòng lệnh.

```bash
uv venv -p 3.12 .venv && uv pip install -p .venv --require-hashes -r requirements.lock
python scripts/fetch_sources.py                       # đặc tả ghim, SHA-256
python scripts/stack.py up                            # hai bản trên 127.0.0.1:8091, :8092
TS_EMAIL=… TS_PASSWORD=… python scripts/run_tests.py <feature> --draft      # lần nháp
TS_EMAIL=… TS_PASSWORD=… python scripts/run_tests.py <feature> --official   # lần chính thức (sau cổng, cây sạch)
python scripts/compare_draft.py <feature>; python scripts/build_rtm.py <feature>; python scripts/diff_versions.py <feature>
python scripts/repro.py <feature> <BUG-nn> --times=2  # tái hiện bug
python -m pytest; python scripts/check_fuzz.py; python scripts/check_docs.py   # máy kiểm
python scripts/stack.py down                          # gỡ bộ, xoá volume
```

## Bắt đầu chức năng mới

- Yêu cầu test mới: chạy tiếp nhận `[0a]` trước; không gửi request tới hệ thống khi `intake.md` chưa có `Chốt HITL #0` (`docs/qa-kit/pipeline-principles-core.md` mục 3.2).
- Đặt tên `<feature>` theo `docs/qa-kit/pipeline-api-fuzzing-schemathesis.md` mục 7 (`<hệ thống>-<luồng>`).
- Số `BUG-xx` trống tiếp theo: xem `qa-runs/toolshop-catalog-cart/defects.md` (đánh tiếp số); `Qn` cũng đánh tiếp.
- Đặc tả, mã nguồn, ảnh của Toolshop không commit (giấy phép "All rights reserved"); chỉ link và tải theo commit ghim.

## Xử lý phát hiện review, báo tiến độ, tài liệu

Theo `docs/qa-kit/rules-core.md` C-24 đến C-34 (ngôn ngữ tài liệu: tiếng Việt; tên file, code, lệnh giữ tiếng Anh).

## Git

- Hỏi chủ đồ án trước mỗi commit và push (C-35).
- Tác giả commit: `MyHanhYuuki <87911349+MyHanhYuuki@users.noreply.github.com>`, cấu hình ở repo; không thêm dòng `Co-Authored-By` (C-37).
- Nhánh chính `main`; message theo Conventional Commits, mô tả tiếng Việt, thân có "Trước / Sau / Vì sao".
- Trước mỗi commit: Gitleaks (ảnh ghim digest như CI) trên cây làm việc, grep đường dẫn máy, tên người dùng máy, email thật, JWT.
