# qa-api-fuzzing-schemathesis

Fuzz REST API theo đặc tả OpenAPI bằng Schemathesis và kiểm thử dựa trên thuộc tính bằng Hypothesis, trên hai bản Toolshop chạy cục bộ.

- **Hệ thống**: Toolshop release 2.5, bản `sprint5-with-bugs` (cài sẵn lỗi) và `sprint5`
- **Feature**: `toolshop-catalog-cart`, API danh mục và giỏ hàng
- **Kết quả**: 11 bug (1 Critical, 2 High), 13 TC, NC 4/4 đỏ đúng chỗ
- **Công cụ**: Python 3.12, pytest, Hypothesis, Schemathesis 4.36.5 (Docker)

## Tóm tắt

- Lần chính thức `run-20261225T043259Z` (commit `be2c3d0`), kết cục `failed` (hợp lệ): fuzz with-bugs 20 operation, 1 241 ca, 41 chữ ký đều có dòng triage; ba thuộc tính đỏ trên with-bugs là bug đã duyệt; thuộc tính và NC của sprint5 xanh, fuzz sprint5 (1 425 ca, 38 chữ ký, gồm vài 5xx) là đối chiếu, không triage.
- Bug nổi bật: BUG-08 xoá hãng, sản phẩm không cần token (Critical); BUG-10 `is_rental=false` trả đúng các sản phẩm cho thuê; BUG-09 tìm kiếm khớp cả mô tả.
- Đối chứng âm NC-1 → NC-4 chứng minh bộ đo bắt được lỗi: đặc tả sai, server trả 500, oracle đảo, mô hình giỏ sai.
- Mọi lần chạy kiểm lại: 0 operation, bộ lọc thừa, đăng nhập hỏng, token hết hạn, operation chỉ nhận 404, đặc tả lệch, test bị skip, báo cáo cũ hay còn token đều không thể ra `passed`.

## Phạm vi

| Bản | Vai | Phạm vi | Thuộc tính |
|---|---|---|---|
| `sprint5-with-bugs` | triage: mọi chữ ký có dòng phân loại | 20 operation danh mục (products, brands, categories) | PR-1 khoảng giá, PR-2 sắp xếp, PR-3 phân trang, PR-6 tìm kiếm, PR-7a / PR-7b lọc |
| `sprint5` | đối chiếu: chữ ký chỉ ghi lại | 19 operation chung, 6 operation giỏ hàng (khảo sát) | thuộc tính danh mục chạy lại làm đối chiếu; PR-5 giỏ hàng (state machine) |

- So hai bản trên 19 operation chung là bằng chứng phụ, không là oracle (`qa-runs/toolshop-catalog-cart/diff-versions.md`).
- Oracle lấy từ requirement mô phỏng (AC-1 → AC-8) và 17 câu trả lời ở `q-and-a.md`, không từ hành vi đang chạy.

## Bug

| Bug | Tiêu đề | Severity | Priority |
|---|---|---|---|
| BUG-08 | `DELETE` hãng, sản phẩm không cần token: xoá thành công | Critical | P1 |
| BUG-10 | `is_rental=false` trả sản phẩm cho thuê | High | P2 |
| BUG-11 | Lọc theo hãng lẫn sản phẩm cho thuê | High | P2 |
| BUG-02 | Tìm loại với `(` trả 500 | Medium | P2 |
| BUG-03 | Id không tồn tại ở `/related` trả 500, trang lỗi debug lộ stack trace | Medium | P2 |
| BUG-06 | Chuỗi số của hãng (`"0"`, slug `"007"`) trả về kiểu số | Medium | P2 |
| BUG-05 | Tìm hãng với chuỗi Unicode có `@` trả 500 | Medium | P2 |
| BUG-09 | Tìm kiếm khớp cả mô tả | Medium | P2 |
| BUG-01 | `between=&sort=0` trả 500 | Low | P3 |
| BUG-04 | `PUT` với khoá lạ trong thân trả 500 | Low | P3 |
| BUG-07 | `PUT` không thân trả 200 | Low | P3 |

Chi tiết, lệnh tái hiện: `qa-runs/toolshop-catalog-cart/defects.md`, `evidence/bugs/`.

## Chạy lại

Cần Python 3.12, [uv](https://docs.astral.sh/uv/), Docker. Tài khoản là tài khoản quản trị demo trong README của Toolshop, chỉ truyền bằng biến môi trường.

```bash
uv venv -p 3.12 .venv && uv pip install -p .venv --require-hashes -r requirements.lock
python scripts/fetch_sources.py                   # đặc tả ghim theo commit, kiểm SHA-256
python scripts/stack.py up                        # 127.0.0.1:8091 (with-bugs), 127.0.0.1:8092 (sprint5)
TS_EMAIL=… TS_PASSWORD=… python scripts/run_tests.py toolshop-catalog-cart --draft
python scripts/compare_draft.py toolshop-catalog-cart   # nháp so với lần chính thức đã commit
python scripts/stack.py down
```

- `python` là Python của `.venv`. Lần chính thức (`--official`) chỉ chạy trên cây đã commit, sau ba nhãn cổng.
- CI (`.github/workflows/checks.yml`): test đơn vị, máy kiểm, hai bản trên runner, lần nháp so lần chính thức, RTM sinh lại, Gitleaks; cần secret `TS_EMAIL`, `TS_PASSWORD`.

## Tài liệu

| Tài liệu | Nội dung |
|---|---|
| `docs/bao-cao-hoan-tat.md` | Báo cáo hoàn tất: môi trường, phủ, triage, bug, giới hạn, cải tiến |
| `docs/ke-hoach-kiem-thu.md` | Kế hoạch kiểm thử, rủi ro, tiêu chí |
| `qa-runs/toolshop-catalog-cart/` | Tiếp nhận, requirement, soát đặc tả, câu hỏi, kế hoạch fuzz, TC, triage, bug, RTM, review |
| `schemathesis-report/toolshop-catalog-cart/` | Báo cáo Schemathesis của lần chính thức, đã che token |
| `docs/ai-log.md` | Nhật ký dùng AI: việc AI làm, sai sót, cách kiểm soát |
| `docs/qa-kit/` | Quy trình, quy tắc, công cụ dùng cho đồ án |
| `tools/strip_debug_pages.py` | Gỡ trang lỗi debug (có mã nguồn Toolshop) khỏi cassette trước khi công bố |

## Giấy phép và nguồn

- Toolshop ([testsmith-io/practice-software-testing](https://github.com/testsmith-io/practice-software-testing)) giữ mọi quyền: repo này không chứa mã, đặc tả hay ảnh của Toolshop; đặc tả tải lúc chạy theo commit ghim, ảnh Docker chạy cục bộ; trang lỗi debug (có mã nguồn) đã gỡ khỏi cassette công bố. Cassette còn dữ liệu mẫu do API trả về (tên sản phẩm, hãng); chủ đồ án quyết giữ dữ liệu này (2026-12-25).
- Schemathesis, Gitleaks chạy bằng ảnh ghim digest; gói Python ghim có hash ở `requirements.lock`.
