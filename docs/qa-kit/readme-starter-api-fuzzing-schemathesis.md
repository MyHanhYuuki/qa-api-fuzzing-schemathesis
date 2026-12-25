# Code mẫu của topic api-fuzzing-schemathesis

Test thuộc tính, cấu hình fuzz, đối chứng âm, script chạy và máy kiểm của topic, đã chạy thử trên hai bản Toolshop cục bộ.

- **Đích khi copy**: gốc repo đồ án; README này thành `docs/qa-kit/readme-starter-api-fuzzing-schemathesis.md`
- **Cần**: Python 3.12, uv, Docker (~700 MiB RAM cho hai bản, ~340 MB ảnh nén); gói ghim có hash ở `requirements.lock`
- **Chạy được ngay**: `python -m pytest`, `python scripts/check_fuzz.py`, `python scripts/check_docs.py`
- **Cần chỉnh**: theo `tooling-api-fuzzing-schemathesis.md` mục 6

## Mục tiêu

- Schemathesis luôn chạy bằng ảnh ghim digest trong mạng compose của bản được test; lệnh dựng từ `fuzz/scope.json`, không nhận tham số tự do.
- Một lần chạy không thể báo đạt sai: 0 operation, bộ lọc rộng hơn phạm vi, đăng nhập hỏng, token hết hạn giữa chừng, operation chỉ nhận 404, đặc tả khác bản đang chạy, `--baseline`, test bị skip, đối chứng âm đỏ sai chỗ, token trong cassette, báo cáo cũ đều cho kết cục khác `passed` hay lỗi máy kiểm; mỗi cách có một test đơn vị đỏ (bảng "Ca đỏ của máy kiểm").
- Quy ước link: README này được copy sang `docs/qa-kit/`, còn code mẫu vào gốc repo, nên mọi tên file ghi trong dấu `…`, không làm link.

## Lệnh

```bash
uv venv -p 3.12 .venv
uv pip install -p .venv --require-hashes -r requirements.lock   # hay: python -m pip install --require-hashes -r requirements.lock
python scripts/fetch_sources.py                    # đặc tả hai bản (URL theo commit, SHA-256 ghim) vào sut/downloads/
python scripts/stack.py up                         # hai bản: 127.0.0.1:8091 (sprint5-with-bugs), 127.0.0.1:8092 (sprint5)
TS_EMAIL=… TS_PASSWORD=… python scripts/run_tests.py example --draft   # tài khoản gõ ở dòng lệnh, không ghi vào file
python scripts/stack.py down                       # gỡ bộ (xoá volume, giữ ảnh)
```

- Lệnh `python` là Python của `.venv` (`.venv/bin/python`, trên Windows `.venv\Scripts\python.exe`).
- `python scripts/check_target.py <url> [<url> …]`: 0 khi mọi URL có trong `qa-targets.json`, 1 khi có URL ngoài danh sách, 2 khi thiếu tham số hay danh sách sai dạng (chỉ nhận `127.0.0.1`, `localhost`, `::1`).
- `python scripts/stack.py up|seed|down|status [--version=with-bugs|sprint5|both]`: `up` dựng lại container và volume, kiểm digest, cổng, SHA-256 của `GET /docs`, rồi seed; `seed` = `migrate:fresh --seed --force` rồi `cache:clear`.
- `python scripts/check_fuzz.py <thư mục st>`: kiểm lại một lần chạy Schemathesis (`test-results/fuzz-<mode>/<feature>/<run>/<bản>/st/`, có `meta.json`).
- `python scripts/diff_versions.py example`, `python scripts/build_rtm.py example`, `python scripts/compare_draft.py example`, `python scripts/repro.py example <BUG-nn|id ca> [--times=N]`, `python scripts/redact.py <thư mục>`: mã thoát ở đầu mỗi script và ở `tooling-api-fuzzing-schemathesis.md` mục 4.

## Biến môi trường

| Biến | Mặc định | Dùng để |
|---|---|---|
| `TS_EMAIL`, `TS_PASSWORD` | không có; bắt buộc cho `run_tests.py` | Tài khoản đăng nhập Toolshop của hook xác thực (vai admin của bộ mẫu); truyền vào container theo tên, không nằm trên dòng lệnh docker |
| `TS_TOKEN` | không có | Token cho `repro.py` (không có thì `repro.py` đăng nhập bằng `TS_EMAIL`, `TS_PASSWORD`) |
| `TS_DB_USER`, `TS_DB_PASSWORD`, `TS_DB_ROOT_PASSWORD` | sinh ngẫu nhiên mỗi lần `stack.py up` | Mật khẩu MariaDB trong bộ (MariaDB không mở cổng) |
| `QA_DOCKER_CONTEXT` | `default` | Docker context của mọi lệnh `docker` |
| `QA_PROJECT_WITH_BUGS`, `QA_PROJECT_SPRINT5` | `fuzz-with-bugs`, `fuzz-sprint5` | Tên project compose (mạng `<project>_default` của Schemathesis) |
| `TS_BASE`, `HYP_PROFILE`, `QA_VERSION`, `QA_RESULTS_FILE`, `QA_RUN_DIR` | do `run_tests.py` đặt | Đích, profile Hypothesis (`draft` / `official`), bản, bản ghi pytest, thư mục của lần chạy |
| `QA_NC` | do test đối chứng âm đặt cho tiến trình con | Móc đột biến của NC-3, NC-4; `run_tests.py` gỡ biến này khỏi phần thường |

## Lần chạy

- Mỗi bản, theo thứ tự: seed rồi `properties` (pytest, `--qa-version=<bản>`); seed rồi `fuzz` (Schemathesis vào thư mục mới rỗng, `redact.py`, luật FG của `lib/report.py`, đối chiếu `triage.md`); `negative` (mỗi NC tự seed, chạy lần đối chứng và lần phá). Proxy NC-2 còn sau lần chạy là `invalid-env` và bị gỡ.
- Ba phần độc lập: `--part=fuzz` không cần `properties`; `--part=negative` chỉ cần bộ đang chạy và đặc tả đã tải.
- Kết cục gộp: mỗi phần của mỗi bản cho bốn danh sách (`run_error`, `invalid_env`, `failed`, `incomplete`); danh sách đầu tiên khác rỗng theo thứ tự đó quyết kết cục của cả lần chạy (`lib/record.py`).
- Vai của lần chạy Schemathesis: `triage` (with-bugs của bộ mẫu) đòi mọi chữ ký có dòng ở `triage.md` (thiếu là `failed`) và mọi operation có ca được nhận (thiếu là `incomplete`); `reference` (sprint5) chỉ ghi chữ ký và độ phủ cho `diff_versions.py`, operation không có ca nhận ghi "không so được"; `survey_operations` (giỏ hàng) chỉ khảo sát.
- Vai `reference` vẫn là `incomplete` khi có cảnh báo `missing_auth` hay khi không operation nào ngoài khảo sát có ca được nhận (tài khoản sai vai, token bị từ chối).
- Dòng của `triage.md` khớp đúng chữ ký (mã ST, operation); dòng `STnnn *` chỉ dùng cho loại `noise`, đường có `*` là lỗi; dòng có Bản "chỉ <bản khác>" không phủ chữ ký của bản đang chạy.
- Lần nháp và lần chính thức dùng cùng profile Hypothesis (khác tên, cùng settings) và cùng seed, `-n` của `scope.json`, nên CI so được lần nháp với lần chính thức.
- Kết cục, mã thoát: `passed` 0; `failed`, `incomplete` 1; đầu vào sai, cổng chưa mở 2; `run-error`, `invalid-env` 3.
- Hồ sơ: lần chính thức `qa-runs/<feature>/run-results/run-<UTC>.json`, lần nháp `test-results/fuzz-draft/<feature>/run-<UTC>.json`.
- Báo cáo công bố: chỉ lần chính thức hợp lệ (`passed`, `failed`, `incomplete`) thay `schemathesis-report/<feature>/<bản>/` bằng `report.json`, `junit.xml` LF, `vcr-failures.yaml` (chỉ các ca JUnit nêu cho mỗi chữ ký) và `RUN_ID`, đã che token; mọi bản được dựng trước ở `test-results/` rồi mới thay.
- Báo cáo không đọc được hay còn token sau khi che làm lần chạy thành `run-error` và giữ báo cáo đã công bố trước đó.
- Đầu ra thô của mọi lần chạy ở `test-results/fuzz-<mode>/<feature>/run-<UTC>/` (không commit); `run_tests.py` che token trong cả thư mục của phần pytest, gồm cassette của NC-1, NC-2.
- Id ca của Schemathesis đổi mỗi lần chạy (chữ ký, số ca thì tất định với cùng seed, `-n`, CSDL vừa seed): `repro.py <BUG-nn>` đi từ dòng triage sang chữ ký rồi sang id ca của lần chạy đã công bố; `repro.py` so mã trạng thái với lúc ghi, không so thân, nên bug phụ thuộc dữ liệu do fuzz tạo (vd BUG-08 cần brand tên `"0"`) cần thêm bước dựng dữ liệu.
- Docker Desktop trên Windows báo `I/O error` khi bind mount một thư mục sâu khoảng 16 cấp: `lib/sut.py` chỉ mount gốc đồ án (chỉ đọc, `/work`) và `test-results/` (ghi); đường dẫn đồ án nên nông.
- Bộ mẫu có PR-1, PR-2, PR-5, một lần chạy Schemathesis mỗi bản và NC-1 → NC-4. Đồ án thêm PR-3, PR-4, PR-6 và feature của mình; phạm vi và cấu hình fuzz của mỗi feature là mục `features.<feature>` của `fuzz/scope.json`, không có thư mục test fuzz riêng.
- Thuộc tính đúng một cách rỗng khi API trả danh sách rỗng: mỗi file thuộc tính PR-1, PR-2 của bộ mẫu có thêm một test chặn dữ liệu cùng mã TC (PR-1: khoảng giá 0–200 có sản phẩm; PR-2: danh sách sắp xếp có ít nhất hai trang).

## Máy kiểm `check_fuzz.py`

| Luật | Kiểm | Quy tắc |
|---|---|---|
| CF-0 | File test của `tests/properties/` và `tests/negative-controls/` nằm trong thư mục `<feature>/` có `qa-runs/<feature>/` | C-04 |
| CF-1 | `fuzz/scope.json` đúng khuôn: một loại bộ lọc, danh sách operation, đủ bốn pha, `checks` là `all`, loại trừ có quyết định, không khoá `baseline`, `max_time` | FZ-06, FZ-07 |
| CF-2 | Không có `--baseline` ở `tests/` (trừ test đơn vị), `fuzz/`, `.github/` | FZ-08 |
| CF-3 | Mỗi test thuộc tính, NC có `@pytest.mark.tc` và `@pytest.mark.version`; không `settings(derandomize=…, database=…)`; profile chỉ đăng ký, nạp ở `tests/conftest.py` | FZ-11 |
| CF-4 | Test thuộc tính không viết cứng URL; gọi API qua fixture `api` | FZ-01, FZ-11 |
| CF-5 | Test NC không ghi vào `sut/downloads/` | FZ-03, FZ-13 |
| CF-6 | Test NC không mở cổng ra máy (`-p <cổng>`, `--publish`) | FZ-13 |
| CF-7 | Mã TC của marker có trong `qa-runs/<feature>/test-cases.csv` | C-04 |
| CF-8 | `fuzz/hooks.py` có `@schemathesis.auth(refresh_interval=N)`, N ≤ 240 | FZ-05 |
| CF-9 | Không còn token JWT ở `schemathesis-report/`, `qa-runs/*/run-results/` | FZ-05 |
| CF-10 | `pytest.mark.skip`, `skipif`, `pytest.skip` trong test thuộc tính, NC: Cảnh báo (lần chạy vẫn `incomplete`) | FZ-12 |
| CF-11 | Mã TC khai ở `fuzz/scope.json` (runs, properties, negative) có trong `test-cases.csv` | C-04 |

Giới hạn: CF-3 đọc marker ở decorator, ở `pytestmark` của module và ở phép gán `test_x = pytest.mark…(Machine.TestCase)`; marker gắn cách khác không được thấy. CF-4, CF-5, CF-6 so theo dòng; chuỗi ghép từ biến không được lần theo.

## Ca đỏ của máy kiểm (`tests/unit/test_false_green.py` FG-00 → FG-17; luật kết cục ở `test_outcomes.py`)

| Mã | Cách báo đạt sai | Máy bắt bằng |
|---|---|---|
| FG-00 | Mốc: báo cáo sạch không có vấn đề, chữ ký là `failures[].operations` | `lib/report.py` `analyze` |
| FG-01 | 0 operation được chọn (st thoát 2), hay thiếu operation của phạm vi | so tập testcase của JUnit với `operations`; `run-error` |
| FG-02 | Bộ lọc khác loại gộp bằng HOẶC, chọn thừa operation | so tập; `command` chỉ có một loại `--include-*`; `scope.json` một loại `filter` |
| FG-03 | Đăng nhập hỏng, mọi request 401 "đúng đặc tả" | `errors`, `operations.errored`, dòng `[auth] token ok` ở stderr: `run-error`; `missing_auth`: `incomplete` (cả vai `reference`) |
| FG-04 | Token hết hạn giữa chừng (sprint5 300 s) | số dòng `token ok` ≥ thời gian chạy / 240; `auth.reauth_broke`; CF-8 |
| FG-05 | `-n` hay số ca quá nhỏ | `-n` của `command` = `max_examples`; `test_cases.generated` ≥ `min_cases`; operation 0 ca: `incomplete` |
| FG-06 | Operation "đạt" vì chỉ nhận 404 / 4xx | `valid_rates` accepted = 0, cảnh báo `missing_test_data`, `low_valid_rate`: `incomplete` (trừ `reference`, `survey_operations`); vai `reference` không operation nào ngoài khảo sát có ca nhận: `incomplete` |
| FG-07 | Đặc tả không khớp bản đang chạy | SHA-256 của `GET /docs` = file đã tải = `sut/sources.json` (`lib/sources.py`); cảnh báo `not_served`, `base_url_mismatch`, `unmatched_filter`: `invalid-env` |
| FG-08 | Seed khác, profile Hypothesis không tất định | `seed` của báo cáo; profile của bản ghi pytest = chế độ chạy, `derandomize` |
| FG-09 | Bỏ bớt check hay pha | `--checks` = `all`, `--phases` đủ bốn; pha `skipped` không được chấp nhận: `incomplete` |
| FG-10 | `--checks` lặp, tham số tự do | mọi cờ của `command` (trừ `--url`, `--report`, `--report-dir`, `--no-color` do `lib/sut.py` thêm) so với `scope.py` `st_args` như đa tập: cờ thừa (`--mode positive`, `-x`, `--max-failures`) hay thiếu là `run-error`; `run_tests.py` không nhận cờ lạ |
| FG-11 | Dữ liệu bẩn, cache cũ | không có thời điểm seed: `invalid-env` |
| FG-12 | `--baseline` nuốt lỗi | `command` có `--baseline`: `run-error`; khoá `baseline` ở `scope.json`; CF-2 |
| FG-13 | PR-5 "xanh" vì skip trên bản không có giỏ | test `skipped`, module bỏ qua lúc thu: `incomplete`; tập TC chạy khác tập khai: `run-error` |
| FG-14 | Đối chứng âm đỏ sai chỗ (proxy bắt rộng) | `lib/nc.py` `nc_verdict`: chữ ký thêm bằng đúng tập mong đợi, không mất chữ ký; NC-3, NC-4 kiểm ví dụ thu nhỏ |
| FG-15 | Token lọt qua cassette (trang lỗi debug) | `redact.py` trên thư mục st và thư mục của mỗi phần pytest (cassette NC), kể cả JWT nằm trong body `"$base64"` của luồng ndjson; còn token ở báo cáo công bố hay đầu ra của phần: `run-error`; CF-9, luật 8 của `check_docs.py`, Gitleaks ở CI; CI chỉ tải bản ghi `run-*.json` của lần nháp |
| FG-16 | Ví dụ lưu từ lần trước | profile có `database`: `run-error` |
| FG-17 | Đọc nhầm báo cáo cũ | thư mục báo cáo mới rỗng; đúng một `json-*.json`; `started_at` sau lần seed |

## File

| File | Là gì | Dùng khi nào | Ai đọc, ai ghi | Chỉnh cho hệ thống mới |
|---|---|---|---|---|
| `.gitattributes` | Lưu văn bản LF ở mọi máy | Copy cùng code mẫu, trước commit đầu | Người dựng dự án | Không |
| `.gitignore` | Không commit `.venv/`, bộ nhớ đệm, `test-results/`, `sut/downloads/`, `.env` | Trước commit đầu | Người dựng dự án | Thêm dòng cho thư mục riêng |
| `.python-version` | Python 3.12 cho uv và trình cài | `uv venv` | uv | Không |
| `.github/workflows/checks.yml` | CI: test đơn vị và máy kiểm; hai bản Toolshop trên runner, lần nháp mọi feature so với lần chính thức, RTM sinh lại so bản commit; Gitleaks ghim digest; action ghim SHA; không bao giờ chạy lần chính thức; cần secret `TS_EMAIL`, `TS_PASSWORD` | Mỗi push lên `main`, mỗi pull request | Người dựng dự án | Nhánh chính khác `main` |
| `pytest.ini` | `pythonpath` (`scripts`, `scripts/lib`), `testpaths` là test đơn vị, marker `tc`, `version` | Mọi lần chạy pytest | pytest | Không |
| `requirements.in` | Gói trực tiếp ghim đúng bản (Hypothesis, pytest, httpx, Schemathesis) | Đổi gói | Người dựng dự án | Gói thêm |
| `requirements.lock` | Mọi gói có hash, `uv pip compile --universal --generate-hashes` (chạy cả Windows và Linux) | Cài đặt | uv, pip | Sinh lại khi đổi `requirements.in` |
| `docker-compose.yml` | Một bản Toolshop: API (ảnh từ `sut/sources.json`), nginx chính thức, MariaDB; digest ghim, cổng `127.0.0.1` | `stack.py` | executor-schemathesis | Ảnh, digest, cổng của hệ thống mới |
| `nginx/api.conf` | Cấu hình FastCGI tự viết thay ảnh web chỉ có arm64 | nginx khởi động | Người dựng dự án | Theo cổng PHP của hệ thống mới |
| `qa-targets.json` | Đích được phép, chỉ `127.0.0.1` | Mọi request | Người dựng dự án ghi; `check_target.py` đọc | Đích đã duyệt ở HITL #0 |
| `sut/sources.json` | URL theo commit, SHA-256 của hai đặc tả; digest ảnh API hai bản và ảnh Schemathesis | `fetch_sources.py`, `stack.py` | Người dựng dự án | Nguồn của hệ thống mới |
| `fuzz/hooks.py` | Hook xác thực (`refresh_interval=240`), in `[auth] token ok` ra stderr | Mỗi lần chạy Schemathesis | script-gen-schemathesis | Cách đăng nhập của hệ thống mới |
| `fuzz/scope.json` | Phạm vi, vai, bộ lọc, seed, `-n`, pha, ngưỡng số ca, TC của mỗi feature, mỗi bản | `run_tests.py`, `check_fuzz.py` | test-impl ghi mục `features.<feature>` ở bước 2 (duyệt ở HITL #2); script-gen-schemathesis đọc | Mục của feature mới |
| `scripts/fetch_sources.py` | Tải, kiểm SHA-256, `--check` | Bước 0, trước mọi lần chạy | orchestrator | Không |
| `scripts/stack.py` | `up`, `seed`, `down`, `status` | Dựng, gỡ bộ | orchestrator, executor-schemathesis | Không |
| `scripts/run_tests.py` | Một lần chạy `--draft` / `--official` | Mọi lần chạy | script-gen-schemathesis (nháp), executor-schemathesis (chính thức) | Không |
| `scripts/check_fuzz.py` | Máy kiểm tĩnh CF-0 → CF-11; kiểm lại thư mục của một lần chạy | `run_tests.py` gọi, CI | script-gen-schemathesis, qa-reviewer | Không |
| `scripts/check_docs.py` | Máy kiểm tài liệu: LF, không BOM, link, khuôn CSV, mã, `triage.md`, cổng, riêng tư, mật khẩu và token trong hồ sơ, kết luận review, chữ hẹn theo bước, độ dài phần mở đầu (luật 12) | Trước lượt soát, CI | Mọi agent viết tài liệu, qa-reviewer | Không |
| `scripts/check_target.py` | Máy kiểm đích, chỉ nhận `127.0.0.1` | Trước mọi công cụ khác gửi request | Mọi agent | Không |
| `scripts/compare_draft.py` | So lần nháp với lần chính thức: cấu hình, chữ ký (cả chữ ký khảo sát), test, NC | CI, trước khi đẩy | Máy, script-gen-schemathesis | Không |
| `scripts/build_rtm.py` | RTM `qa-runs/<feature>/rtm.md`, cột Bug từ `defects.md` | Sau lần chính thức | orchestrator, bug-reporter | Không |
| `scripts/diff_versions.py` | Chữ ký hai bản trên operation chung, sinh `diff-versions.md` | Sau lần chính thức | executor-schemathesis | Tên hai bản |
| `scripts/repro.py` | Lệnh `curl` từ cassette nhắm `127.0.0.1`, gửi lại N ≥ 2 lần, so mã trạng thái | Bước bug | bug-reporter | Không |
| `scripts/redact.py` | Che JWT trong mọi file văn bản của thư mục báo cáo | `run_tests.py` gọi; trước khi commit báo cáo | Máy, người làm | Không |
| `scripts/lib/env.py` | Hai bản, cổng, tên project, Docker context, tài khoản, máy kiểm đích | Mọi script, test | Script | Bản, cổng của hệ thống mới |
| `scripts/lib/gates.py` | Nhãn cổng HITL #0 → #2 (có ngày, gộp, ủy quyền), file chưa commit, HEAD | `run_tests.py`, `check_docs.py` | Script | Không |
| `scripts/lib/scope.py` | Đọc, kiểm `fuzz/scope.json`, dựng tham số `st run` | `run_tests.py`, `check_fuzz.py` | Script | Không |
| `scripts/lib/report.py` | Đọc báo cáo JSON, JUnit, cassette, stderr; luật FG; `triage.md`; che token | `run_tests.py`, `check_fuzz.py`, `repro.py` | Script | Không |
| `scripts/lib/record.py` | Kết cục, mã thoát, đọc bản ghi pytest, `code_hash` | `run_tests.py`, `build_rtm.py`, `compare_draft.py` | Script | Không |
| `scripts/lib/nc.py` | Phán quyết đối chứng âm, chuẩn hoá id của ví dụ thu nhỏ | Test NC, `compare_draft.py` | Script | Không |
| `scripts/lib/sources.py` | Tải có thử lại (5xx, 429, lỗi mạng), SHA-256 đủ 64 ký tự, ảnh ghim | `fetch_sources.py`, `run_tests.py`, `stack.py` | Script | Không |
| `scripts/lib/sut.py` | Docker: compose mỗi bản, seed, kiểm container, `GET /docs`, chạy Schemathesis, proxy NC-2 | `stack.py`, `run_tests.py`, test NC | Script | Lệnh seed của hệ thống mới |
| `scripts/lib/csvutil.py` | Khuôn `test-cases.csv`, `viewpoint.csv`, đọc CSV | `check_docs.py`, `build_rtm.py`, `check_fuzz.py` | Script | Không |
| `scripts/lib/pytest_record.py` | Plugin pytest: chọn test theo bản, ghi kết quả, settings Hypothesis | `run_tests.py`, test NC | Script | Không |
| `tests/conftest.py` | Profile Hypothesis `official`, `draft`; fixture `base_url` (qua máy kiểm đích), `api` | Test thuộc tính, NC | script-gen-schemathesis | Không |
| `tests/properties/example/test_pr1_price_range.py` | TC-002 PR-1: lọc theo khoảng giá; test chặn dữ liệu rỗng | Bước 0, CI | script-gen-schemathesis | Gỡ cùng bộ mẫu (tooling mục 6) |
| `tests/properties/example/test_pr2_sort.py` | TC-001 PR-2: sắp xếp theo giá qua các trang; móc NC-3; test chặn dữ liệu rỗng | Như trên | script-gen-schemathesis | Như trên |
| `tests/properties/example/test_pr5_cart.py` | TC-003 PR-5: state machine giỏ hàng (sprint5); móc NC-4 | Như trên | script-gen-schemathesis | Như trên |
| `tests/negative-controls/example/test_nc.py` | TC-006 → TC-009: NC-1 → NC-4, mỗi NC chạy tiến trình con | Như trên | script-gen-schemathesis | Như trên |
| `tests/negative-controls/example/nc1_spec.py` | Bản sao đặc tả có trường bắt buộc giả (NC-1) | Test NC-1 | script-gen-schemathesis | Như trên |
| `tests/negative-controls/example/nc2_proxy.py` | Proxy đột biến trả 500 cho một operation (NC-2) | Test NC-2 | script-gen-schemathesis | Như trên |
| `tests/unit/fakes.py` | Báo cáo Schemathesis, JUnit, cassette, bản ghi pytest giả; token dựng lúc chạy | `python -m pytest` | Máy | Không |
| `tests/unit/test_false_green.py` | Ca đỏ FG-00 → FG-17 (bảng trên) | `python -m pytest` | Máy | Không |
| `tests/unit/test_outcomes.py` | Bảng kết cục, mã thoát, triage (dòng `*`, cột Bản), nhãn cổng các dạng (gồm Cổng ủy quyền) | `python -m pytest` | Máy | Không |
| `tests/unit/test_checkers.py` | `check_docs` (khuôn, luật 12, triage, token, BOM, feature sai), `check_target`, `check_fuzz` CF-n, test chặn dữ liệu rỗng của thuộc tính, `build_rtm` thiếu cột | `python -m pytest` | Máy | Không |
| `tests/unit/test_records.py` | `compare_draft` (cả chữ ký khảo sát), `build_rtm` (cột Bug), `diff_versions` | `python -m pytest` | Máy | Không |
| `tests/unit/test_tools.py` | `fetch_sources` (thử lại, SHA-256), `redact`, `repro`, đọc JUnit, cờ `run_tests.py`, công bố báo cáo của lần chính thức, che đầu ra của phần pytest, `scope.json` | `python -m pytest` | Máy | Không |
| `qa-runs/example/intake.md` | Phiếu tiếp nhận mẫu; `Chốt HITL #0` để trống nên lần chính thức bị chặn | Bước 0 | orchestrator | Gỡ cùng bộ mẫu (tooling mục 6) |
| `qa-runs/example/q-and-a.md` | Câu hỏi oracle mẫu Q1 → Q8; `Chốt HITL #1` để trống | Bước 0 | orchestrator | Như trên |
| `qa-runs/example/fuzz-plan.md` | Kế hoạch fuzz mẫu: FR-01, FR-02, PR, NC, so hai bản; `Chốt HITL #2` để trống | Bước 0 | test-impl | Như trên |
| `qa-runs/example/requirement/requirement.md` | AC-1 → AC-5 của bộ mẫu | RTM | test-design | Như trên |
| `qa-runs/example/test-cases.csv` | TC-001 → TC-009 theo khuôn 19 cột | RTM, `check_docs.py` | test-impl | Như trên |
| `qa-runs/example/viewpoint.csv` | VP-01 → VP-08 theo khuôn 9 cột, một dòng ngoài phạm vi | `check_docs.py` | test-design | Như trên |
| `qa-runs/example/triage.md` | Triage 42 chữ ký của lần chạy with-bugs (seed 42, `-n` 50): 9 bug, lệch đặc tả, dữ liệu test, nhiễu | `run_tests.py`, `repro.py` | executor-schemathesis | Như trên |
| `qa-runs/example/defects.md` | BUG-01 → BUG-09 của bộ mẫu, cột Bug của RTM | `build_rtm.py` | bug-reporter | Như trên |

## Liên hệ với thư mục khác

- Sau khi copy: file trong bảng nằm ở gốc repo đồ án; README này là `docs/qa-kit/readme-starter-api-fuzzing-schemathesis.md`; tài liệu nhắc dưới đây nằm ở `docs/qa-kit/`.
- `tooling-api-fuzzing-schemathesis.md`: công nghệ ghim (mục 1), cây thư mục (mục 2), dựng môi trường (mục 3), lệnh và hợp đồng script (mục 4), khuôn file (mục 5), việc cần chỉnh (mục 6).
- `pipeline-api-fuzzing-schemathesis.md`: thứ tự lần chạy chính thức, bảng kết cục, phân loại triage.
- Agent dùng script: script-gen-schemathesis (test, lần nháp), executor-schemathesis (lần chính thức, so hai bản), orchestrator (tải nguồn, dựng bộ, RTM), bug-reporter (`repro.py`), mọi agent viết tài liệu (máy kiểm).

## Ghi chú

- Không đóng gói file của hệ thống được test: đặc tả Toolshop ("all rights reserved") tải lúc chạy theo commit ghim, không commit; ảnh Toolshop chỉ chạy cục bộ.
- Ảnh Toolshop, nginx, MariaDB, Schemathesis (MIT), Gitleaks (MIT) ghim digest ở `docker-compose.yml`, `sut/sources.json` và CI; Hypothesis (MPL-2.0), pytest, httpx ghim có hash ở `requirements.lock`.
- Code mẫu tự viết từ tài liệu Schemathesis, Hypothesis và đặc tả của hai bản; `scripts/lib/gates.py`, `scripts/check_docs.py`, `scripts/build_rtm.py` chỉnh từ code mẫu Python của topic `database-sql` trong kit.
