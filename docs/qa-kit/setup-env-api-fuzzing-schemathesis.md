# Phiếu môi trường của đồ án fuzz API (setup-env-api-fuzzing-schemathesis)

Phiếu người dùng điền trước khi mở đồ án fuzz API và kiểm thử dựa trên thuộc tính, và việc AI làm sau đó.

- **Ai điền**: AI điền trước từ `intake.md`, chủ đồ án xác nhận trước bước 0
- **Ô bắt buộc**: cột "Bắt buộc" ghi Có; ô trống thì AI hỏi, gom một lần (C-19)
- **Bí mật**: chỉ ghi tên biến (C-39)
- **Danh sách kiểm**: CK-KICKOFF-01 → 06 ([kickoff-checklist-core.md](kickoff-checklist-core.md) mục 1); FZ-01 → FZ-05

## Cách điền

- Giá trị đọc được từ tài liệu đã có ở mục "Nháp setup-env" của `qa-runs/<feature>/intake.md`; chỉ hỏi ô còn `Thiếu`.
- Điền cột **Giá trị** ngay trong bản copy `docs/qa-kit/setup-env-api-fuzzing-schemathesis.md` của đồ án (CK-KICKOFF-02). Dùng hệ thống mẫu của topic thì chép cột ví dụ sang cột giá trị rồi sửa ô khác đi; chép bằng script thì đọc lại file sau khi ghi và ghi cách làm ở `docs/ai-log.md`.
- Cột **Ví dụ (Toolshop)** là giá trị của lần thăm dò 2026-12-24: Toolshop release 2.5, hai bản `sprint5-with-bugs` và `sprint5` chạy bằng ảnh Docker, Schemathesis 4.36.5, Hypothesis 6.178.0; không chép sang đồ án mới nếu hệ thống khác.
- Topic fuzz bằng tài khoản ghi, sửa, xoá dữ liệu: đích chỉ loopback (`localhost`, `127.0.0.1`, `[::1]`); tên dịch vụ Docker chỉ dùng bên trong compose, không là đích của script; đích khác cần văn bản cho phép của chủ hệ thống ở phiếu HITL #0 (C-47, FZ-01).
- Code nguồn và ảnh của hệ thống được test không đi kèm kit hay đồ án: chỉ ghi repo, commit, SHA-256 hay digest (FZ-03).

## 1. Hệ thống được test và đích

| Ô | Giá trị | Bắt buộc | Ví dụ (Toolshop) | Dùng ở đâu |
|---|---|---|---|---|
| Hệ thống mẫu: repo, release, commit, giấy phép | `testsmith-io/practice-software-testing`, release `2.5` = commit `9e7736c3841ec2bbb9a6822c9e6602353b7b9a65`; giấy phép "All rights reserved": chỉ xem, sao, chạy với mục đích riêng, nội bộ, phi thương mại; không host, không phân phối bản công khai | Có | `testsmith-io/practice-software-testing`, release `2.5` = commit `9e7736c3841ec2bbb9a6822c9e6602353b7b9a65`; giấy phép "All rights reserved": chỉ xem, sao, chạy với mục đích riêng, nội bộ, phi thương mại; không host, không phân phối bản công khai | README đồ án, kế hoạch test (FZ-03) |
| Bản trong bộ, ảnh và digest | API with-bugs, API sprint5 `2.5`, nginx `1.30.9-alpine` thay ảnh web chỉ có arm64, MariaDB `10.6.11`, Schemathesis `4.36.5` ([tooling-api-fuzzing-schemathesis.md](tooling-api-fuzzing-schemathesis.md) mục 1); không cần ảnh giao diện, không cần `cron` | Có | API with-bugs, API sprint5 `2.5`, nginx `1.30.9-alpine` thay ảnh web chỉ có arm64, MariaDB `10.6.11`, Schemathesis `4.36.5` ([tooling-api-fuzzing-schemathesis.md](tooling-api-fuzzing-schemathesis.md) mục 1); không cần ảnh giao diện, không cần `cron` | `docker-compose.yml`, `run-results/` (FZ-02) |
| Danh sách đích được phép: mỗi đích, vai trò | `http://127.0.0.1:8091` (with-bugs), `http://127.0.0.1:8092` (sprint5) | Có | `http://127.0.0.1:8091` (with-bugs), `http://127.0.0.1:8092` (sprint5) | `qa-targets.json` (có commit); `scripts/check_target.py` |
| Cổng chỉ mở trên `127.0.0.1`; tên biến bí mật | Mọi cổng compose trên `127.0.0.1`, MariaDB không mở cổng; `TS_DB_USER`, `TS_DB_PASSWORD`, `TS_DB_ROOT_PASSWORD` (CSDL), `TS_EMAIL`, `TS_PASSWORD` (tài khoản fuzz), `TS_TOKEN` (chỉ khi tái hiện) | Có | Mọi cổng compose trên `127.0.0.1`, MariaDB không mở cổng; `TS_DB_USER`, `TS_DB_PASSWORD`, `TS_DB_ROOT_PASSWORD` (CSDL), `TS_EMAIL`, `TS_PASSWORD` (tài khoản fuzz), `TS_TOKEN` (chỉ khi tái hiện) | Biến môi trường gõ ở dòng lệnh (CI đặt); không ghi vào file nào (FZ-05) |
| Shell, hệ điều hành, Python, uv | Windows, Docker Desktop (VM 7,5 GiB), Git Bash; Python 3.12, uv 0.12.3; không cần Node cho đồ án | Có | Windows, Docker Desktop (VM 7,5 GiB), Git Bash; Python 3.12, uv 0.12.3; không cần Node cho đồ án | [tooling-api-fuzzing-schemathesis.md](tooling-api-fuzzing-schemathesis.md) mục 3 |
| RAM, đĩa | Hai bản cùng lúc khoảng 430 MiB sau khởi động, 650 MiB sau fuzz; ảnh tải mới khoảng 340 MB nén | Không | Hai bản cùng lúc khoảng 430 MiB sau khởi động, 650 MiB sau fuzz; ảnh tải mới khoảng 340 MB nén | kế hoạch test, rủi ro |

## 2. Nguồn ghim

| Ô | Giá trị | Bắt buộc | Ví dụ (Toolshop) | Dùng ở đâu |
|---|---|---|---|---|
| Đặc tả OpenAPI từng bản: file, commit, SHA-256 | `<bản>/API/storage/api-docs/api-docs.json` @ `9e7736c3`; with-bugs SHA-256 `4f3e8d5b1d78c1a5bba104c45964afea9e2a40af7f89daf5dd3e6f596dd3f603` (OpenAPI 3.0.0, 57 operation); sprint5 `a1b79c7e0df4ee64f3ae0fbc76401c1e2071fc5fbaa00bb8b89d482df09e9580` (OpenAPI 3.2.0, 81 operation, Schemathesis đếm 88) | Có | `<bản>/API/storage/api-docs/api-docs.json` @ `9e7736c3`; with-bugs SHA-256 `4f3e8d5b1d78c1a5bba104c45964afea9e2a40af7f89daf5dd3e6f596dd3f603` (OpenAPI 3.0.0, 57 operation); sprint5 `a1b79c7e0df4ee64f3ae0fbc76401c1e2071fc5fbaa00bb8b89d482df09e9580` (OpenAPI 3.2.0, 81 operation, Schemathesis đếm 88) | `sut/sources.json`; `fetch_sources.py`; so với `GET /docs` (FZ-03) |
| Gói Python ghim trong lock | `hypothesis==6.178.0`, `pytest==9.2.0`, `httpx==0.29.0`, `schemathesis==4.36.5`; `requirements.lock` sinh bằng `uv pip compile --generate-hashes --universal --python-version 3.12` | Có | `hypothesis==6.178.0`, `pytest==9.2.0`, `httpx==0.29.0`, `schemathesis==4.36.5`; `requirements.lock` sinh bằng `uv pip compile --generate-hashes --universal --python-version 3.12` | `requirements.in`, `requirements.lock` |
| Bản công cụ trong ảnh Schemathesis | Python 3.14 bản free-threaded, `hypothesis` 6.177.1: khác bản của venv, ghi cả hai vào báo cáo | Có | Python 3.14 bản free-threaded, `hypothesis` 6.177.1: khác bản của venv, ghi cả hai vào báo cáo | `run-results/` (FZ-02) |

## 3. Phạm vi fuzz, tài khoản, cấu hình

| Ô | Giá trị | Bắt buộc | Ví dụ (Toolshop) | Dùng ở đâu |
|---|---|---|---|---|
| Phạm vi triage: bản, biểu thức chọn, số operation | with-bugs: `^/(products\|brands\|categories)`, 20 operation (products 7, brands 6, categories 7); 19 có ở cả hai bản, `GET /categories/{categoryId}` chỉ with-bugs | Có | with-bugs: `^/(products\|brands\|categories)`, 20 operation (products 7, brands 6, categories 7); 19 có ở cả hai bản, `GET /categories/{categoryId}` chỉ with-bugs | `fuzz/scope.json`; HITL #0 (FZ-06) |
| Phạm vi của bản thứ hai và lý do | sprint5: operation danh mục để so và giỏ hàng để khảo sát (bộ mẫu: 19 operation danh mục chung, 6 operation giỏ hàng ở `survey_operations`, vai `reference`); with-bugs không có `/carts` (quyết định chủ kit 47) | Có | sprint5: operation danh mục để so và giỏ hàng để khảo sát (bộ mẫu: 19 operation danh mục chung, 6 operation giỏ hàng ở `survey_operations`, vai `reference`); with-bugs không có `/carts` (quyết định chủ kit 47) | `fuzz/scope.json`; `fuzz-plan.md` |
| Tài khoản fuzz (vai), nơi lấy | Tài khoản quản trị demo trong README của hệ thống mẫu (phủ operation có `security`); vai là câu hỏi requirement | Có | Tài khoản quản trị demo trong README của hệ thống mẫu (phủ operation có `security`); vai là câu hỏi requirement | Biến `TS_EMAIL`, `TS_PASSWORD`; hook `fuzz/hooks.py` |
| Hạn token, khoảng làm mới | with-bugs `expires_in` 15 600 000 giây; sprint5 300 giây; `refresh_interval` 240 giây | Có | with-bugs `expires_in` 15 600 000 giây; sprint5 300 giây; `refresh_interval` 240 giây | Hook xác thực (FZ-05) |
| Seed, `-n`, pha, check | `--seed 42`, `-n 50`, `--phases examples,coverage,fuzzing,stateful`, `--checks all`, `--workers 1`; with-bugs 1 241 ca trong khoảng 31 giây | Có | `--seed 42`, `-n 50`, `--phases examples,coverage,fuzzing,stateful`, `--checks all`, `--workers 1`; with-bugs 1 241 ca trong khoảng 31 giây | `fuzz/scope.json`; `fuzz-plan.md` (FZ-07) |
| Ngưỡng số ca tối thiểu (FG-05) | Vd ≥ 20 × số operation trong phạm vi (bộ mẫu: `min_cases` 400 với with-bugs, 500 với sprint5); con số chốt ở HITL #2 | Có | Vd ≥ 20 × số operation trong phạm vi (bộ mẫu: `min_cases` 400 với with-bugs, 500 với sprint5); con số chốt ở HITL #2 | `fuzz/scope.json` |
| Lệnh seed lại bộ | `php artisan migrate:fresh --seed --force` rồi `php artisan cache:clear` trong container API | Có | `php artisan migrate:fresh --seed --force` rồi `php artisan cache:clear` trong container API | `stack.py seed` (FZ-04) |

## 4. Phạm vi và người quyết

| Ô | Giá trị | Bắt buộc | Ví dụ (Toolshop) | Dùng ở đâu |
|---|---|---|---|---|
| Feature đầu tiên → tên `<hệ thống>-<luồng>`; luồng trong phạm vi | `toolshop-catalog-cart`: danh mục sản phẩm (products, brands, categories) và giỏ hàng | Có | `toolshop-catalog-cart`: danh mục sản phẩm (products, brands, categories) và giỏ hàng | [pipeline-api-fuzzing-schemathesis.md](pipeline-api-fuzzing-schemathesis.md) mục 7 |
| Ngoài phạm vi và lý do | Người dùng, hoá đơn, thanh toán, yêu thích, giao diện; route ngoài đặc tả (`/logs/laravel.log`: ứng viên bug ngoài phạm vi); tải | Có | Người dùng, hoá đơn, thanh toán, yêu thích, giao diện; route ngoài đặc tả (`/logs/laravel.log`: ứng viên bug ngoài phạm vi); tải | bảng phủ, báo cáo hoàn tất |
| Người trả lời câu hỏi requirement (vai PM) | Chủ đồ án đóng vai PM; câu trả lời ghi ở `q-and-a.md` | Có | Chủ đồ án đóng vai PM; câu trả lời ghi ở `q-and-a.md` | HITL #1 |
| Chủ đồ án; người duyệt HITL #0 → #3, commit / push; cổng ủy quyền (nếu có) | Chủ đồ án; có ủy quyền thì nên có review khởi động của project-manager (FZ-18) | Có | Chủ đồ án; có ủy quyền thì nên có review khởi động của project-manager (FZ-18) | [pipeline-api-fuzzing-schemathesis.md](pipeline-api-fuzzing-schemathesis.md) mục 5 |
| Repo đích; công khai hay riêng tư | Công khai được: chỉ test và kết quả; không mã, ảnh hay đặc tả của hệ thống mẫu; báo cáo đã che token | Có | Công khai được: chỉ test và kết quả; không mã, ảnh hay đặc tả của hệ thống mẫu; báo cáo đã che token | C-41, FZ-03 |
| Tác giả commit | Một tác giả cố định, email noreply của GitHub | Có | Một tác giả cố định, email noreply của GitHub | `CLAUDE.md` của đồ án (C-37) |
| Công cụ quét bí mật trước commit (cài thêm phải hỏi, C-44) | Gitleaks (bắt JWT nếu báo cáo chưa che), hoặc chưa cài: ghi rủi ro | Không | Gitleaks (bắt JWT nếu báo cáo chưa che), hoặc chưa cài: ghi rủi ro | C-39, FZ-05 |

## 5. Sau khi phiếu điền xong

AI làm theo thứ tự, báo tiến độ sau mỗi mốc (C-27). Trước mục này: tiếp nhận `[0a]` và HITL #0 đã chốt.

1. Kiểm phiếu: mọi ô Bắt buộc có giá trị, không chứa mật khẩu hay token (CK-KICKOFF-02, 03).
2. Copy kit (`kickoff-copy.mjs --topic=api-fuzzing-schemathesis`), kiểm bản copy (CK-KICKOFF-07 → 10).
3. Bước 0 theo [pipeline-api-fuzzing-schemathesis.md](pipeline-api-fuzzing-schemathesis.md) mục 4 (thẻ "Bước 0") và [tooling-api-fuzzing-schemathesis.md](tooling-api-fuzzing-schemathesis.md) mục 3, 6.
4. `CLAUDE.md`, `docs/ai-log.md`, kế hoạch test (hai dòng hệ thống được test, bảng phủ dự kiến, phạm vi hai bản và giới hạn), requirement của feature đầu (CK-KICKOFF-12 → 17). Thuộc tính và cấu hình fuzz không viết ở đây: test-design viết nháp ở bước 1, duyệt ở HITL #1, #2.

## Nguồn

- Khung theo `setup-env-api-contract-pact.md` của kit.
- Phiên bản, digest, SHA-256, số operation, hạn token, RAM, thời gian: lần thăm dò của topic 2026-12-24 (K); giấy phép, release, gói PyPI kiểm lại 2026-12-25 ([sources-core.md](sources-core.md) mục 2.17).
- Phạm vi tách hai bản, script Python, bản ghim: quyết định chủ kit 47.
- Hai dòng hệ thống được test: [doc-standard-core.md](doc-standard-core.md) mục 15 quy tắc 6.
