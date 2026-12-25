# Công cụ và cấu trúc của đồ án fuzz API (tooling-api-fuzzing-schemathesis)

Công nghệ, cây thư mục, môi trường, lệnh, hợp đồng script, khuôn file, việc cần chỉnh và công cụ agent của code mẫu topic `api-fuzzing-schemathesis`.

- **Topic nền**: không có; code mẫu Python tự đủ
- **Công cụ**: Schemathesis 4.36.5 (ảnh ghim digest), Hypothesis 6.178.0, pytest 9.2.0, httpx 0.29.0, Python 3.12, uv
- **Hệ thống mẫu**: Toolshop release 2.5, hai bản, ảnh ghim digest (phiếu [setup-env-api-fuzzing-schemathesis.md](setup-env-api-fuzzing-schemathesis.md))
- **Lần thăm dò**: 2026-12-24, hai bản song song, Schemathesis seed 42, PR-2, PR-5, NC-1 → NC-4

## Quy ước

- Lệnh, đường dẫn là của code mẫu; giá trị chỉ đúng với hệ thống mẫu ghi "Ví dụ (Toolshop)".
- Mục 2, 4, 5 là hợp đồng giữa tài liệu và code mẫu của topic: biến môi trường (mục 3), luật `CF-n` → quy tắc, kết cục và hồ sơ (mục 4), khuôn file (mục 5); bảng file đầy đủ và ca đỏ `FG-nn` của test đơn vị nằm ở README của code mẫu. Chỗ nào tài liệu và code mẫu khác nhau thì code mẫu là hành vi thật, tài liệu sửa cùng commit (C-31).
- Đổi hợp đồng ở mục 4, 5 (tên file đầu ra, cột CSV, nhãn cổng, kết cục, mã thoát, khoá của `scope.json`) là đổi số phụ của kit: sửa script, agent và máy kiểm cùng lúc.
- Code mẫu viết bằng Python (quyết định chủ kit 47): test là Python, đầu vào của máy kiểm (báo cáo JSON, JUnit, cassette YAML, kết quả pytest) đọc bằng thư viện chuẩn, hook xác thực và proxy NC-2 đã là Python; công cụ của chính kit (`tools/`) giữ Node và không thuộc đồ án.
- Số đo là của lần thăm dò trên một máy; chúng minh họa cách đọc, không phải ngưỡng.

## 1. Công nghệ ghim bản

| Thành phần | Bản ghim | Giấy phép | Ghi chú |
|---|---|---|---|
| Schemathesis (ảnh) | `schemathesis/schemathesis:4.36.5`, digest `sha256:99257264f68626e01d55a07478fc8a58f4f6a4a09d1899c1ddc5a98fb3239ba4` | MIT | Chạy lần nháp, chính thức, NC; ảnh chứa Python 3.14 bản free-threaded và `hypothesis` 6.177.1; chạy trong mạng compose, `--rm` |
| Schemathesis (gói) | `schemathesis==4.36.5` trong `requirements.lock` | MIT | Có trong lock để dùng thư viện khi cần; lần chạy fuzz luôn bằng ảnh ghim, không bằng `st` của venv |
| Hypothesis | `hypothesis==6.178.0` | MPL-2.0 | `@given`, `RuleBasedStateMachine`; profile `official` / `draft` |
| pytest, httpx | `pytest==9.2.0`, `httpx==0.29.0` | MIT, BSD-3-Clause | Chạy thuộc tính, NC; gọi API |
| Python | 3.12 (`.python-version`) | PSF | Lock `--universal` có marker cho Windows và Linux |
| uv | 0.12.3 ở lần thăm dò; PyPI có 0.14.0 ngày 2026-12-25 | MIT hoặc Apache-2.0 | `uv pip compile --generate-hashes --universal --python-version 3.12`; `uv pip install --require-hashes` |
| API with-bugs | `testsmith/practice-software-testing-sprint5-with-bugs-api:2.5`, `sha256:20f0de5742ad0f27bf414058b040ee56d4c85016858fef01b53c2de88adf55dd` | All rights reserved | php-fpm 8.3, cổng 9000 trong mạng compose |
| API sprint5 | `testsmith/practice-software-testing-sprint5-api:2.5`, `sha256:881cb7ecd76477994728648c0c16f6e9d2beed0f0217734843a32a7bb92553f0` | All rights reserved | Như trên; id ULID |
| nginx | `nginx:1.30.9-alpine`, `sha256:83cc137be6094da4a311e2882a048eb15d463ff06250f4c05dd611d27468bdce` | BSD-2-Clause | Thay ảnh web chỉ có arm64 của hệ thống mẫu; cấu hình `nginx/api.conf` tự viết |
| MariaDB | `yobasystems/alpine-mariadb:10.6.11`, `sha256:8bb25ca2d68c81118fcf745959560de2f316a178abf9decc8bb5b6f86c929084` | GPL-2.0 | Như compose gốc; không mở cổng |
| Docker, Docker Compose | Docker Desktop hay Docker Engine có Docker Compose | | Lần thăm dò: Docker Desktop 29.4.2, context `default` |

- Không bundle code, cấu hình hay ảnh của hệ thống mẫu vào đồ án: chỉ ghi URL theo commit, SHA-256, tên ảnh và digest (FZ-02, FZ-03).
- Không dùng tag `latest` hay `stable` của ảnh Schemathesis: digest của `latest` đổi ngay hôm thăm dò (FZ-02).

## 2. Cấu trúc thư mục

- **Thư mục bỏ qua**: `.venv`, `sut/downloads`, `test-results`, `__pycache__`, `.pytest_cache`, `.hypothesis` (môi trường Python, đặc tả tải về, lần nháp, bộ nhớ đệm)

```
docker-compose.yml          một bản Toolshop (api + nginx + mariadb), digest ghim, cổng 127.0.0.1, mật khẩu CSDL từ biến môi trường
nginx/api.conf              cấu hình fastcgi tự viết (không chép từ ảnh của hệ thống mẫu)
qa-targets.json             đích được phép: http://127.0.0.1:8091 (with-bugs), http://127.0.0.1:8092 (sprint5)
requirements.in  requirements.lock      (uv, --generate-hashes --universal)
sut/sources.json            URL + commit + SHA-256 của hai file đặc tả; digest ảnh
sut/downloads/              đặc tả tải về (không commit)
fuzz/
  hooks.py                  xác thực (refresh_interval 240), in [auth] token ok ra stderr mỗi lần lấy token
  scope.json                phạm vi và cấu hình Schemathesis của từng feature, từng bản (mục 5)
scripts/
  fetch_sources.py  stack.py  run_tests.py  check_fuzz.py  check_docs.py  check_target.py
  compare_draft.py  build_rtm.py  repro.py  redact.py  diff_versions.py
  lib/                      env, gates, scope, report, record, nc, sources, sut, csvutil, pytest_record
tests/
  conftest.py                             profile Hypothesis official / draft; fixture base_url (qua máy kiểm đích), api
  properties/<feature>/test_pr*.py        Hypothesis + pytest + httpx; marker tc, version
  negative-controls/<feature>/            nc1_spec.py, nc2_proxy.py, test_nc*.py: mỗi NC chạy tiến trình con, chỉ đạt khi đỏ đúng chỗ
  unit/                                   test đơn vị của script (ca đỏ FG-nn)
schemathesis-report/<feature>/<bản>/      báo cáo lần chính thức hợp lệ: report.json, junit.xml (LF), vcr-failures.yaml đã che, RUN_ID; không HAR, ndjson
test-results/fuzz-draft/<feature>/        hồ sơ lần nháp run-<UTC>.json (không commit)
test-results/fuzz-<mode>/<feature>/run-<UTC>/   đầu ra thô của mọi lần chạy (không commit)
.github/workflows/checks.yml              CI: job checks (test đơn vị, máy kiểm), stack (hai bản, lần nháp, so chính thức), secrets (Gitleaks)
qa-runs/<feature>/
  intake.md  q-and-a.md  requirement/requirement.md  fuzz-plan.md  viewpoint.csv  test-cases.csv
  triage.md  defects.md  evidence/bugs/<BUG>/  rtm.md (sinh)  run-results/run-<UTC>.json  reviews/
```

- Không có thư mục `tests/fuzz/<feature>/`: phạm vi và cấu hình Schemathesis của mỗi feature là mục `features.<feature>` của `fuzz/scope.json` (mục 5).
- Feature mẫu `example` có PR-1, PR-2 (with-bugs), PR-5 (sprint5), một lần chạy Schemathesis mỗi bản (FR-01, FR-02) và NC-1 → NC-4; PR-3, PR-4, PR-6 là ví dụ thuộc tính đồ án có thể thêm (pipeline mục 4, bước 2); đồ án thêm feature của mình. Bảng file đầy đủ (gồm `.gitignore`, `pytest.ini`, test đơn vị) ở README của code mẫu, sau khi copy nằm ở `docs/qa-kit/` của đồ án.
- Docker Desktop trên Windows báo `I/O error` khi bind mount thư mục sâu khoảng 16 cấp: code mẫu chỉ mount gốc đồ án (chỉ đọc) và `test-results/` (ghi) vào container Schemathesis; giữ đường dẫn đồ án nông. (Khuyến nghị; K lần chạy thật của code mẫu 2026-12-25)

## 3. Dựng môi trường

- Python: `uv venv -p 3.12 .venv`, rồi `uv pip install -p <python của .venv> --require-hashes -r requirements.lock` (lần thăm dò: 14 giây); script chạy bằng Python của `.venv` (`.venv/bin/python` trên Linux, `.venv\Scripts\python.exe` trên Windows). Lệnh trong tài liệu ghi gọn là `python scripts/<x>.py`.
- Mỗi script tự thêm `scripts/lib` vào đường dẫn import và đặt stdout UTF-8 ở đầu file (LFZ-08).
- Tải đặc tả: `python scripts/fetch_sources.py` (cần mạng ngoài một lần mỗi file; sau đó chạy offline).
- Dựng, seed, gỡ: `python scripts/stack.py up [--version=with-bugs|sprint5|both]`, `seed`, `status`, `down`. Mỗi bản là một project compose riêng (mạng riêng), nên hai bản chạy song song.
- Không file nào có commit chứa giá trị bí mật; giá trị gõ ở dòng lệnh hay CI đặt.

| Biến | Mặc định | Dùng để |
|---|---|---|
| `TS_EMAIL`, `TS_PASSWORD` | Không có; bắt buộc (`run_tests.py` mã 2 khi thiếu) | Tài khoản của hook xác thực; truyền vào container theo tên, không nằm trên dòng lệnh docker; ở CI là secret của repo |
| `TS_TOKEN` | Không có; tùy chọn | Token cho `repro.py`; không có thì `repro.py` đăng nhập bằng `TS_EMAIL`, `TS_PASSWORD` |
| `TS_DB_USER`, `TS_DB_PASSWORD`, `TS_DB_ROOT_PASSWORD` | Sinh ngẫu nhiên mỗi lần `stack.py up` khi chưa đặt | Mật khẩu MariaDB trong bộ (MariaDB không mở cổng) |
| `QA_DOCKER_CONTEXT` | `default` | Docker context của mọi lệnh `docker` |
| `QA_PROJECT_WITH_BUGS`, `QA_PROJECT_SPRINT5` | `fuzz-with-bugs`, `fuzz-sprint5` | Tên project compose (mạng `<project>_default` của Schemathesis) |

- Biến khác (đích, profile Hypothesis, bản, đường dẫn bản ghi, móc đột biến của NC) do `run_tests.py` và test NC đặt cho tiến trình con; người dùng không đặt.
- Docker gọi bằng context đã định; trên Git Bash, tham số có đường dẫn trong container có thể bị đổi (như topic `database-sql`). (Khuyến nghị; K lần thăm dò 2026-12-24)

Ví dụ (Toolshop) đo ở lần thăm dò: `up --wait` mỗi bản 12 giây khi ảnh có sẵn; seed 4 giây / 9 giây; Schemathesis n=50 with-bugs 30–35 giây (20 operation), sprint5 51–54 giây (39 operation); PR-2 dưới 1 giây; PR-5 khoảng 83 giây (30 ví dụ, 50 bước).

## 4. Lệnh và hợp đồng script

| Việc | Lệnh | Ai chạy |
|---|---|---|
| Tải, kiểm đặc tả | `python scripts/fetch_sources.py` | orchestrator (bước 0), khi đổi nguồn |
| Dựng, seed, gỡ bộ | `python scripts/stack.py up [--version=…] \| seed \| down \| status` | orchestrator; `run_tests.py` tự gọi |
| Kiểm đích trước công cụ khác | `python scripts/check_target.py <url> [<url> …]` | mọi agent, trước `curl` hay công cụ khác |
| Máy kiểm fuzz | `python scripts/check_fuzz.py [<run-dir>…]` | script-gen-schemathesis, qa-reviewer; `run_tests.py` tự gọi |
| Máy kiểm tài liệu | `python scripts/check_docs.py` | mọi agent viết tài liệu, qa-reviewer |
| Lần nháp | `python scripts/run_tests.py <feature> --draft [--part=properties\|fuzz\|negative] [--version=…]` | script-gen-schemathesis, qa-reviewer |
| Lần chính thức | `python scripts/run_tests.py <feature> --official` (đủ ba phần, cả hai bản) | chỉ executor-schemathesis, sau cổng HITL |
| So nháp với chính thức | `python scripts/compare_draft.py <feature>` | CI; script-gen-schemathesis trước khi đẩy |
| So hai bản | `python scripts/diff_versions.py <feature>` | executor-schemathesis, sau lần chính thức |
| RTM | `python scripts/build_rtm.py <feature>` | orchestrator, sau lần chính thức |
| Tái hiện bug | `python scripts/repro.py <feature> <BUG-nn\|id ca> [--times=N]` | bug-reporter |
| Che token | `python scripts/redact.py <report-dir>` | `run_tests.py` tự gọi; người làm trước khi commit báo cáo |

Mã thoát:

| Script | Mã thoát |
|---|---|
| `fetch_sources.py` | 0 xong; 1 sai SHA-256 (xoá file tạm, in đủ hai giá trị 64 ký tự) hay không tải được; lỗi 5xx, 429, lỗi mạng thử lại vài lần, sai SHA-256 không thử lại (LCDC-16) |
| `stack.py` | 0 / 1 / 2; `up` kiểm digest từng container, cổng chỉ `127.0.0.1`, chờ healthy, so SHA-256 của `GET /docs` với `sut/sources.json`; `seed` = `migrate:fresh --seed --force` rồi `cache:clear` |
| `check_target.py` | 0 mọi URL trong `qa-targets.json`; 1 có URL ngoài danh sách; 2 thiếu tham số, danh sách sai dạng hay có đích công khai |
| `check_fuzz.py` | 0 / 1 có lỗi / 2 đầu vào sai |
| `check_docs.py` | 0 / 1 khi có lỗi (gồm CSV có BOM) / 2 khi feature truyền vào không có `qa-runs/<feature>/` |
| `compare_draft.py` | 0 khớp; 1 khác (liệt kê chữ ký, chữ ký khảo sát, test id chỉ ở một bên); 2 đầu vào sai hay khác cấu hình (seed, `-n`, digest, SHA-256 đặc tả) |
| `diff_versions.py` | 0 luôn (bằng chứng phụ); 2 đầu vào sai |
| `build_rtm.py` | 0 / 1 / 2 |
| `repro.py` | 0 tái hiện; 1 không tái hiện; 2 đầu vào sai |
| `redact.py` | 0; 1 còn JWT sau khi che |
| `run_tests.py` | `passed` 0; `failed`, `incomplete` 1; đầu vào sai, cổng chưa mở 2; `run-error`, `invalid-env` 3 ([pipeline-api-fuzzing-schemathesis.md](pipeline-api-fuzzing-schemathesis.md) mục 6.1) |

**`run_tests.py`**:

- Đúng một trong `--draft` / `--official`. `--part` (`properties`, `fuzz`, `negative`) và `--version` chỉ dùng với `--draft`; lần chính thức chạy đủ ba phần trên cả hai bản.
- Ba phần độc lập: `--part=fuzz` không cần `properties`, `--part=negative` chỉ cần bộ đang chạy và đặc tả đã tải.
- Mã 2 khi thiếu `qa-runs/<feature>/`, `fuzz/scope.json` thiếu hay sai, đích ngoài `qa-targets.json`, đặc tả sai SHA-256, thiếu `TS_EMAIL` / `TS_PASSWORD`.
- `--official` thêm: nhãn `Chốt HITL #0`, `#1`, `#2` đã điền (dạng có ngày, dạng gộp của HITL #0, hay dạng ủy quyền có dòng ngày ở bảng "Cổng ủy quyền" của `q-and-a.md`); file quyết định đã commit; cây sạch (ghi SHA commit); container đúng digest.
- Thứ tự mỗi bản: `stack seed` → thuộc tính (pytest, profile `official`) → `stack seed` → Schemathesis (lệnh dựng từ `scope.json`: seed, `-n`, `--checks all`, bốn pha, `--workers 1`, bộ lọc phạm vi, báo cáo vào thư mục mới rỗng) → `redact` → `check_fuzz` → negative (mỗi NC: seed lại, lần đối chứng và lần phá cùng seed) → gỡ proxy NC-2, kể cả khi lỗi.
- Hồ sơ (`qa-runs/<feature>/run-results/run-<UTC>.json` ở lần chính thức; `test-results/fuzz-draft/<feature>/run-<UTC>.json` ở lần nháp):
  - môi trường: kết cục, mã thoát, commit, digest từng container, SHA-256 đặc tả, seed, `-n`, pha, bản Schemathesis và Hypothesis (ảnh và venv), settings của profile;
  - kết quả: số operation chọn / thử, số ca, chữ ký, kết quả pytest theo test id, kết quả từng NC, kết cục từng phần, thời điểm seed. Khoá chính xác ở code mẫu.
- Gộp kết cục (`scripts/lib/record.py`): mỗi phần của mỗi bản cho bốn danh sách lý do `run_error`, `invalid_env`, `failed`, `incomplete`; danh sách đầu tiên khác rỗng theo thứ tự đó quyết kết cục của cả lần chạy; cả bốn rỗng là `passed`.
- Lần chính thức dựng báo cáo đã che ở `test-results/fuzz-official/<feature>/run-<UTC>/<bản>/publish/` (cassette chỉ giữ các id ca mà JUnit nêu cho mỗi chữ ký; file `RUN_ID` ghi mã lần chạy), rồi chỉ khi lần chạy hợp lệ mới thay `schemathesis-report/<feature>/<bản>/`.
- Báo cáo không đọc được (thiếu hay thừa báo cáo JSON) hay còn token sau khi che, ở báo cáo sẽ công bố hay ở đầu ra của phần pytest (gồm cassette NC-1, NC-2): lần chạy `run-error`, báo cáo cũ giữ nguyên.
- Id ca của Schemathesis đổi mỗi lần chạy; chữ ký và số ca thì tất định với cùng seed, `-n` và CSDL vừa seed. Vì vậy nháp so với chính thức theo chữ ký, không theo id ca.

**`check_fuzz.py`**: đọc báo cáo JSON (nguồn chính), JUnit và cassette của lần chạy để bắt FG-01 → FG-17 ([pipeline-api-fuzzing-schemathesis.md](pipeline-api-fuzzing-schemathesis.md) mục 6.4); không tham số thì chạy phần tĩnh trên cây đồ án với luật `CF-n`. Luật tĩnh CF-0 → CF-11:

| Luật | Kiểm | Quy tắc |
|---|---|---|
| CF-0 | File test của `tests/properties/`, `tests/negative-controls/` nằm trong thư mục `<feature>/` có `qa-runs/<feature>/` | C-04 |
| CF-1 | `fuzz/scope.json` đúng khuôn (mục 5): một loại bộ lọc, danh sách operation, đủ bốn pha, `checks` là `all`, loại trừ có quyết định, không khoá `baseline`, `max_time` | FZ-06, FZ-07 |
| CF-2 | Không có `--baseline` ở `tests/` (trừ test đơn vị), `fuzz/`, `.github/` | FZ-08 |
| CF-3 | Mỗi test thuộc tính, NC có `@pytest.mark.tc` và `@pytest.mark.version`; không `settings(derandomize=…, database=…)`; profile chỉ đăng ký, nạp ở `tests/conftest.py` | FZ-11 |
| CF-4 | Test thuộc tính không viết cứng URL; gọi API qua fixture `api` | FZ-01, FZ-11 |
| CF-5 | Test NC không ghi vào `sut/downloads/` | FZ-03, FZ-13 |
| CF-6 | Test NC không mở cổng ra máy (`-p <cổng>`, `--publish`) | FZ-13 |
| CF-7 | Mã TC của marker có trong `qa-runs/<feature>/test-cases.csv` | C-04 |
| CF-8 | `fuzz/hooks.py` có `@schemathesis.auth(refresh_interval=N)`, N ≤ 240 | FZ-05 |
| CF-9 | Không còn token JWT ở `schemathesis-report/`, `qa-runs/*/run-results/` | FZ-05 |
| CF-10 | `pytest.mark.skip`, `skipif`, `pytest.skip` trong test thuộc tính, NC: Cảnh báo (lần chạy vẫn `incomplete`) | FZ-12 |
| CF-11 | Mã TC khai ở `fuzz/scope.json` (`runs`, `properties`, `negative`) có trong `test-cases.csv` | C-04 |

- Giới hạn: CF-3 đọc marker ở decorator, ở `pytestmark` của module và ở phép gán `test_x = pytest.mark…(Machine.TestCase)`; CF-4, CF-5, CF-6 so theo dòng, chuỗi ghép từ biến không được lần theo.

**`compare_draft.py`**: so theo chữ ký (Schemathesis; chữ ký của operation khảo sát, khoá `survey.findings`, so và in riêng) và test id (pytest), cùng seed, `-n`, digest, SHA-256 đặc tả; chuỗi thu nhỏ của Hypothesis so sau khi chuẩn hoá id (thay ULID hay id số bằng chỉ số trong danh mục). Chưa có lần chính thức thì lần nháp phải đủ ba phần, cả hai bản.

**`diff_versions.py`**: chỉ trên giao operation của hai đặc tả; chữ ký xếp `chỉ with-bugs`, `chỉ sprint5`, `cả hai`, `không so được`; ghi vào cột "Bản" của triage, không đổi kết cục (FZ-15). Bản vai `reference` (sprint5 của bộ mẫu) chỉ ghi chữ ký và độ phủ; operation có tham số id không có ca được nhận ở bản đó nên ghi "không so được".

**`repro.py`**: `<BUG-nn>` đi từ dòng triage sang chữ ký rồi sang id ca của lần chạy đã công bố (id ca ghi ở lần trước không dùng lại được); dựng `curl` nhắm `127.0.0.1`, gửi lại N ≥ 2 lần và chỉ so mã trạng thái với lúc ghi, không so thân. Bug phụ thuộc dữ liệu do chính fuzz tạo (vd BUG-08 của bộ mẫu cần brand tên `"0"`) cần thêm bước dựng dữ liệu.

## 5. Khuôn file

**`fuzz/scope.json`**: nguồn duy nhất của tham số Schemathesis (FZ-07); phạm vi của feature là mục `features.<feature>`. Mỗi feature có `account` (vai của `TS_EMAIL`), `runs` theo từng bản, `properties` và `negative` (mã TC phải chạy trên từng bản). Mỗi mục của `runs`:

- `role`: `triage` (mọi chữ ký ngoài `survey_operations` cần dòng triage, mọi operation ngoài `survey_operations` cần ca được nhận) hay `reference` (phát hiện và độ phủ được ghi lại cho `diff_versions.py`; lần chạy vẫn `incomplete` khi có `missing_auth` cho operation ngoài khảo sát hay khi không operation nào ngoài khảo sát có ca được nhận);
- `spec` (bản có file đặc tả dùng), `filter` (đúng một: `include_path_regex` hay `include_name`), `operations` (đúng tập operation bộ lọc chọn), `survey_operations` (tập con chỉ khảo sát, không đòi ca được nhận);
- `seed`, `max_examples`, `phases` (bốn pha), `checks` (`all`), `exclude_checks` (mỗi mục ghi check và quyết định ở `fuzz-plan.md`), `accepted_phase_skips`, `min_cases` (FG-05), `tc` (mã TC của lần chạy).
- Không có khoá cho `--baseline`, `--max-time` hay tham số tự do; script từ chối các tham số đó. Ví dụ đầy đủ: `fuzz/scope.json` của code mẫu.

**`viewpoint.csv`** (9 cột: 8 cột của khuôn chung, thêm `version`):

```
viewpoint_id,axis,description,priority,linked_ac,scope,source,screen,version
VP-01,property,"Sắp xếp theo giá tăng không giảm qua ranh giới trang",high,AC-2,in,Q2,,both
```

- `axis`: `property`, `state-machine`, `operation`, `auth`, `version-diff`, `negative-control`; `scope` là `in` hay `out`; `screen` để trống.

**`test-cases.csv`** (19 cột: 16 cột của khuôn chung, thêm `part`, `version`, `fuzz_ref`):

```
tc_id,viewpoint_id,title,preconditions,steps,expected_result,test_data_ref,priority,type,technique,automation_feasibility,linked_ac,tags,status,notes,screen,part,version,fuzz_ref
TC-001,VP-01,"PR-2 sắp xếp theo giá","CSDL vừa seed","1. pytest PR-2, profile official","Giá không giảm trong trang và qua trang",,high,property,Property-based,automatable,AC-2,property,approved,"",,properties,both,PR-2
```

- `part`: `properties`, `fuzz`, `negative`, `manual` (khớp `--part` của `run_tests.py`; `manual` là TC chạy tay).
- `version`: `with-bugs`, `sprint5`, `both`.
- `fuzz_ref`: `PR-n` (thuộc tính), `FR-nn` (một lần chạy Schemathesis khai ở `fuzz-plan.md`), `NC-n`; nhiều mã ngăn bằng `;`.

**`triage.md`**: khung ở [template-triage-api-fuzzing-schemathesis.md](template-triage-api-fuzzing-schemathesis.md); bảng chữ ký có các cột `Chữ ký`, `Bản`, `Loại`, `Id ca`, `Lý do`, `Liên kết`; `Loại` thuộc năm loại của pipeline mục 6.3; `Bản` thuộc `with-bugs`, `sprint5`, `chỉ with-bugs`, `chỉ sprint5`, `cả hai`, `không so được`.
- Chữ ký khớp chính xác `METHOD /path`; `STnnn *` chỉ đứng một mình và chỉ cho loại `noise` (phủ mọi operation của mã đó); đường có `*` ở chỗ khác là lỗi.
- Dòng có `Bản` = `chỉ <bản khác>` không phủ chữ ký của bản đang chạy.

**`fuzz-plan.md`**: khung ở [template-fuzz-plan-api-fuzzing-schemathesis.md](template-fuzz-plan-api-fuzzing-schemathesis.md).

**Nhãn cổng** (`run_tests.py --official` và `check_docs.py` dùng chung `scripts/lib/gates.py`): `- **Chốt HITL #0**:` ở `intake.md`, `- **Chốt HITL #1**:` ở `q-and-a.md`, `- **Chốt HITL #2**:` ở `fuzz-plan.md`.

- Giá trị đã điền có dạng `YYYY-MM-DD, <người duyệt>` (ngày có thật, không sau hôm nay).
- `Chốt HITL #0` gộp vào HITL #1: `gộp HITL #1, YYYY-MM-DD, <người duyệt>` (khuôn của `template-intake-core.md`).
- Cổng ủy quyền: `ủy quyền cho <agent>, xem bảng Cổng ủy quyền …`, kèm dòng của cổng ở bảng đầu tiên dưới tiêu đề `## Cổng ủy quyền` của `q-and-a.md` (cột `Cổng`, `Người được ủy quyền`, `Ngày ủy quyền`; cùng agent, ngày thật).
- Không tính: còn `<…>`, thiếu ngày, ngày sau hôm nay, chữ như `chưa`, `không`, `TBD`.

**Marker của test thuộc tính và NC**: `@pytest.mark.tc("TC-xxx")` (mã TC của `test-cases.csv`), `@pytest.mark.version("<bản>")`; settings lấy từ profile, không ghi đè trong test.

**`evidence/bugs/<BUG-nn>/`**: `repro-output.txt` do `repro.py <feature> <BUG-nn>` ghi (lệnh `curl`, N ≥ 2 lần, token đã che), id ca VCR, chữ ký, ví dụ thu nhỏ của thuộc tính khi có; thân phản hồi chỉ vài dòng.

## 6. Code mẫu: việc cần chỉnh khi dùng hệ thống khác

- **Tên hệ thống cũ**: không có (Toolshop là hệ thống mẫu của topic; giá trị riêng gom ở các file dưới)

| File | Chỉnh gì | Vì sao |
|---|---|---|
| `qa-targets.json` | Đích đã duyệt ở HITL #0 | Mọi request kiểm danh sách này (C-47, FZ-01) |
| `docker-compose.yml`, `nginx/api.conf` | Ảnh và digest, cổng chỉ `127.0.0.1`, cách dựng web trước API | Môi trường lặp lại được (FZ-02) |
| `sut/sources.json` | URL theo commit, SHA-256 của đặc tả từng bản, digest | Nguồn kiểm được (FZ-03) |
| `fuzz/hooks.py` | Đường đăng nhập, trường token, khoảng làm mới theo hạn token | Xác thực (FZ-05) |
| `fuzz/scope.json` | Phạm vi, vai từng bản, seed, `-n`, ngưỡng | Phạm vi đã duyệt (FZ-06, FZ-07) |
| `scripts/lib/env.py` (`VERSIONS`) | Tên bản, cổng `127.0.0.1` của nginx, tên project compose từng bản | Mọi script và test đọc bản, cổng từ đây (FZ-01, FZ-02) |
| `scripts/diff_versions.py` (`BASE`, `OTHER`) | Tên hai bản được so | So hai bản trên giao operation (FZ-15) |
| Lệnh seed ở `scripts/lib/sut.py` (hàm `seed`: `migrate:fresh --seed --force` rồi `cache:clear`) | Cách đưa CSDL và cache về trạng thái biết trước | FZ-04 |
| `tests/properties/<feature>/`, `tests/negative-controls/<feature>/` | Test của feature | Feature mới |
| Feature mẫu `example` của code mẫu: `tests/properties/example/`, `tests/negative-controls/example/`, `qa-runs/example/`, mục `features.example` của `fuzz/scope.json` | Giữ làm smoke của bước 0; khi không cần thì gỡ cả bốn phần trong một commit (gỡ thiếu một phần thì `check_fuzz.py` CF-0, CF-11 và job CI `stack` báo lỗi, `check-kit.mjs --project` K21 báo Lỗi từng file thiếu) | Bộ mẫu chứng minh môi trường và gác |
| Workflow CI | Nhánh chính khi khác `main` | CI chạy nháp mọi feature, so với lần chính thức |
| Còn lại (`run_tests.py`, `check_fuzz.py`, `check_docs.py`, `compare_draft.py`, `build_rtm.py`, `repro.py`, `redact.py`, các file khác của `lib/`, test đơn vị) | Không chỉnh | Máy kiểm của quy tắc |

- Hệ thống chỉ có một bản: bỏ phần so hai bản (`diff_versions.py` không có đầu vào), cột "Bản" của triage ghi tên bản duy nhất; ghi giới hạn ở kế hoạch test.
- Hệ thống không có lệnh seed: dựng lại container và volume trước mỗi lần chạy thay cho seed; thời gian mỗi lần dài hơn, ghi ở kế hoạch test. (Khuyến nghị; K ý của kit, chưa thử)
- Phải tự tạo cho mỗi feature: `qa-runs/<feature>/intake.md`, `q-and-a.md`, `requirement/requirement.md`, `fuzz-plan.md`, `viewpoint.csv`, `test-cases.csv`, mục của feature trong `fuzz/scope.json`.

## 7. Bảng công cụ của agent

Topic không có `mcp-api-fuzzing-schemathesis.md`: không agent nào dùng công cụ MCP hay trình duyệt; agent làm việc bằng công cụ tệp và lệnh ở mục 4.

| Agent | Công cụ MCP | Dùng để |
|---|---|---|
| intake | Không có | Phiếu tiếp nhận, danh sách đích, phạm vi operation; không request trước HITL #0 |
| test-design | Không có | Đọc đặc tả đã tải, request `GET` tới đích đã duyệt, câu hỏi requirement, thuộc tính nháp |
| test-impl | Không có | `test-cases.csv`, `fuzz-plan.md`, `fuzz/scope.json` |
| script-gen-schemathesis | Không có | Thuộc tính, cấu hình fuzz, NC, hook; `check_fuzz.py`; lần nháp `--draft`, triage nháp |
| executor-schemathesis | Không có | Lần chạy chính thức `--official`, `diff_versions.py`, triage; báo orchestrator khi cần dựng lại bộ |
| bug-reporter | Không có | Bug từ triage kèm `curl` của `repro.py` |
| qa-reviewer | Không có | Soát theo `CK-FZ`, chạy máy kiểm |
| project-manager | Không có | Review khởi động (khi có cổng ủy quyền, FZ-18), tiến độ, bảng phủ, báo cáo |

- Dòng `tools:` của agent không đổi lúc copy (lớp công cụ của topic rỗng); kiểm bằng `node tools/check-kit.mjs --project=<đồ án>` ở kit.

## 8. Nâng phiên bản

- Schemathesis: ghim tag và digest mới của ảnh ở compose / script và bảng mục 1, cùng bản trong `requirements.lock`; đọc ghi chú phát hành từ bản đang ghim (mã ST, tên check, khoá báo cáo JSON có thể đổi); chạy test đơn vị, lần nháp đủ ba phần; NC phải vẫn đỏ đúng chỗ. Lần chính thức của bản cũ và bản mới không so chữ ký với nhau.
- Hypothesis, pytest, httpx: sửa `requirements.in`, sinh lại `requirements.lock` bằng uv (`--universal --generate-hashes`), chạy test đơn vị, PR, NC-3, NC-4.
- Hệ thống mẫu: bản mới là đích mới (HITL #0 bổ sung): đặc tả theo commit mới, SHA-256 mới, digest mới; triage mới; kết quả trước / sau không trộn trong một RTM.

## Nguồn

- Phiên bản, digest, giấy phép, thời gian, bẫy của Python trên Windows, cách dựng nginx: lần thăm dò của topic 2026-12-24 (K, Khuyến nghị); bản gói kiểm lại trên PyPI 2026-12-25 ([sources-core.md](sources-core.md) mục 2.17).
- Mục 2, 4, 5: hợp đồng chung giữa tài liệu và code mẫu của topic (cụm 9b); khuôn theo `tooling-api-contract-pact.md` mục 2, 4, 5; ngôn ngữ Python theo quyết định chủ kit 47.
- Schemathesis, Hypothesis, uv: O tài liệu chính thức đọc 2026-12-25 ([sources-core.md](sources-core.md) mục 2.17).
