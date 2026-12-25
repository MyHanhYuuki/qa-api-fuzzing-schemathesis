# Quy tắc riêng fuzz API và kiểm thử dựa trên thuộc tính (rules-api-fuzzing-schemathesis)

Quy tắc riêng của fuzz API theo đặc tả bằng Schemathesis và thuộc tính nghiệp vụ bằng Hypothesis, mỗi quy tắc một mã `FZ-nn`; đọc sau `rules-core.md`.

- **Áp dụng cho**: orchestrator, agent của topic `api-fuzzing-schemathesis`, người làm cùng
- **Mã**: `FZ-01` → `FZ-18`
- **Hiệu lực**: Bắt buộc hoặc Khuyến nghị (cách đọc ở [rules-core.md](rules-core.md) mục 1)
- **Topic nền**: không có; topic tự đủ
- **Khi trái quy tắc core**: quy tắc này thắng, lý do ghi trong khối

## 1. Cách đọc

- Khối `### FZ-nn. <tên>` có 5 nhãn như quy tắc core: **Quy tắc**, **Vì sao**, **Kiểm bằng**, **Hiệu lực**, **Nguồn** ([rules-core.md](rules-core.md) mục 1).
- Mã nguồn P, L, O, K ở [sources-core.md](sources-core.md) mục 1; trang chính thức của nguồn O (tài liệu Schemathesis, Hypothesis, uv, repo Toolshop) và ngày đọc ở [sources-core.md](sources-core.md) mục 2.17. "K lần thăm dò" là lần thử môi trường của topic ngày 2026-12-24.
- Topic chưa có đồ án thật (topic viết trước đồ án theo vòng đời kit, quyết định chủ kit 17, 47): phần lấy từ quyết định 47 và C-47 là Bắt buộc; phần từ nguồn O và lần thăm dò là Khuyến nghị tới khi đồ án dùng thật.
- Không lặp quy tắc core: chỗ đã có (C-02 test phải fail được, C-04 đối chiếu số test, C-09 oracle từ yêu cầu, C-47 đích được phép, C-48 không nới oracle, C-49 kết quả không tất định) thì khối ở đây trỏ mã và chỉ thêm phần riêng của fuzz.
- Mã theo luật số ở [doc-standard-core.md](doc-standard-core.md) mục 9; tiền tố `FZ` (fuzzing) dài 2 chữ; luật của máy kiểm `check_fuzz.py` mang mã `CF-n` (như `CC-n` của topic `api-contract-pact`), CF-0 → CF-11, bảng CF → quy tắc ở [tooling-api-fuzzing-schemathesis.md](tooling-api-fuzzing-schemathesis.md) mục 4; `FG-nn` là mã của cách báo đạt sai ([pipeline-api-fuzzing-schemathesis.md](pipeline-api-fuzzing-schemathesis.md) mục 6.4), không phải quy tắc.
- Lệnh, tên file của code mẫu theo [tooling-api-fuzzing-schemathesis.md](tooling-api-fuzzing-schemathesis.md) mục 2, 4, 5; kết cục và mã thoát ở pipeline mục 6.1.

## 2. Đích, môi trường và nguồn

### FZ-01. Chỉ gửi request tới đích trong danh sách; Schemathesis luôn nhận `--url` đã duyệt; ghi dữ liệu chỉ trên bản dựng lại được
- **Quy tắc**:
  - Mọi request (khám phá, thuộc tính, Schemathesis, NC, tái hiện) chỉ tới URL có trong `qa-targets.json`; ngoài danh sách thì script từ chối, không hỏi lại, không đổi danh sách.
  - Schemathesis luôn chạy với `--url` là đích được phép (hay tên dịch vụ trong mạng compose của chính bản đó); không để công cụ chọn `servers[0]` của đặc tả, vì đặc tả của hệ thống mẫu khai host công khai trước host cục bộ.
  - Fuzz bằng tài khoản quản trị ghi, sửa, xoá dữ liệu: chỉ trên bản chạy cục bộ dựng lại được từ ảnh ghim; không bao giờ trên hệ thống thật, dùng chung hay bản công khai của hệ thống mẫu.
  - Mọi cổng của `docker-compose.yml` chỉ mở trên `127.0.0.1`; CSDL không mở cổng.
- **Vì sao**: fuzz sinh hàng nghìn request, một phần cố ý sai; chạy nhầm đích là tác động hệ thống không được phép (C-47). Cảnh báo `base_url_mismatch` của Schemathesis cho thấy URL khác đặc tả.
- **Kiểm bằng**: máy: `run_tests.py` từ chối đích ngoài danh sách (mã 2); `stack.py up` kiểm cổng chỉ `127.0.0.1`; cảnh báo `base_url_mismatch` → `invalid-env`; `scripts/check_target.py` trước công cụ khác; qa-reviewer CK-FZ-19.
- **Hiệu lực**: Bắt buộc
- **Nguồn**: C-47; quyết định chủ kit 47; K lần thăm dò 2026-12-24 (`servers` của đặc tả)

### FZ-02. Mọi ảnh ghim digest, kể cả ảnh Schemathesis; ảnh web chỉ có arm64 thay bằng nginx chính thức; ghi môi trường vào mỗi lần chạy
- **Quy tắc**:
  - Mọi dịch vụ của bộ (API hai bản, nginx, MariaDB) và ảnh Schemathesis chạy bằng tag số bản kèm digest; không dùng `latest` hay `stable`; `stack.py up` kiểm digest từng container.
  - Ảnh web của hệ thống mẫu chỉ có arm64: compose của code mẫu dùng ảnh nginx chính thức đa kiến trúc với cấu hình fastcgi tự viết, không chép cấu hình của ảnh gốc (LFZ-01).
  - Mỗi lần chạy ghi digest từng ảnh, bản Schemathesis và Hypothesis trong ảnh, bản Hypothesis, pytest, httpx trong venv, SHA-256 đặc tả, seed, `-n`, pha.
- **Vì sao**: Schemathesis phát hành 6 bản trong 9 ngày và `latest` đổi digest ngay hôm thăm dò; chữ ký thay đổi theo bản công cụ, nên không ghim thì không so được nháp với chính thức. Ảnh arm64 chạy bằng giả lập chậm và cần QEMU trên CI.
- **Kiểm bằng**: máy: `stack.py up`, `run_tests.py --official` (sai digest là `invalid-env`); qa-reviewer CK-FZ-19.
- **Hiệu lực**: Bắt buộc cho ghim digest (quyết định chủ kit 47); Khuyến nghị cho phần còn lại
- **Nguồn**: quyết định chủ kit 47; K lần thăm dò 2026-12-24 (Docker Hub, tần suất phát hành, kiến trúc ảnh)

### FZ-03. Đặc tả tải theo URL ghim commit, kiểm SHA-256 và so với `GET /docs` của bản đang chạy; không commit, không sửa bản tải về; giấy phép hệ thống mẫu
- **Quy tắc**:
  - `sut/sources.json` ghi URL theo commit, SHA-256 của file đặc tả từng bản, digest ảnh; `fetch_sources.py` tải vào `sut/downloads/`, sai SHA-256 thì xoá file tạm, in đủ hai giá trị 64 ký tự, thoát 1; lỗi 5xx, 429, lỗi mạng thử lại vài lần.
  - `stack.py up` so SHA-256 của `GET /docs` của bản đang chạy với giá trị đã ghim; khác là `invalid-env` (đặc tả không mô tả bản đang chạy).
  - File tải về không commit; NC cần sửa đặc tả thì sửa bản sao tạm.
  - Hệ thống mẫu Toolshop theo giấy phép "All rights reserved" (chỉ xem, sao, chạy với mục đích riêng, nội bộ, phi thương mại; cấm host, phân phối bản công khai): đồ án chỉ chạy cục bộ, không chép mã hay cấu hình của hệ thống, chỉ công bố test và kết quả.
- **Vì sao**: đặc tả là đầu vào của mọi ca Schemathesis; dùng đặc tả của bản khác thì mọi operation chỉ nhận 4xx mà vẫn "chạy" (FG-07).
- **Kiểm bằng**: máy: `fetch_sources.py` (ca kiểm âm ở bước 0), `stack.py up`, `check_fuzz.py` (NC không ghi vào `sut/downloads/`); qa-reviewer CK-FZ-19.
- **Hiệu lực**: Khuyến nghị (chưa có quy tắc core hay quyết định chủ kit Bắt buộc về giấy phép, không đóng gói tài liệu của bên thứ ba; đề xuất nâng mức chờ chủ kit ở BL-91)
- **Nguồn**: O văn bản `LICENSE` của repo Toolshop (đọc 2026-12-25); K lần thăm dò 2026-12-24; cách làm như nguồn ghim của topic `api-contract-pact` và DB-13 của topic `database-sql`

### FZ-04. Seed lại CSDL và xoá cache ngay trước mỗi phần, mỗi lần chạy, mỗi đối chứng âm
- **Quy tắc**:
  - `stack.py seed` gồm `migrate:fresh --seed --force` và `cache:clear` (bản mẫu); chạy ngay trước phần thuộc tính, trước Schemathesis, trước mỗi NC, kể cả giữa hai lần chạy cùng seed để so tất định.
  - Lần chạy ghi thời điểm seed; báo cáo có thời điểm bắt đầu trước thời điểm seed thì không được đọc (FG-17).
- **Vì sao**: fuzz bằng tài khoản quản trị sửa, xoá dữ liệu (lần thăm dò: tên brand đổi thành ký tự lạ, số sản phẩm giảm); hai lần không seed lại cho chữ ký khác nhau. Hệ thống mẫu cache phản hồi `GET` phía máy chủ, sau seed vẫn trả id cũ nếu không xoá cache (LFZ-02, LFZ-12).
- **Kiểm bằng**: máy: `run_tests.py` gọi seed theo thứ tự cố định, seed lỗi hay thiếu là `invalid-env`; qa-reviewer CK-FZ-16.
- **Hiệu lực**: Khuyến nghị
- **Nguồn**: K lần thăm dò 2026-12-24

### FZ-05. Tài khoản qua biến môi trường; hook xác thực làm mới token trước khi hết hạn; báo cáo che token trước khi commit
- **Quy tắc**:
  - Email, mật khẩu của tài khoản fuzz chỉ ở biến môi trường (`TS_EMAIL`, `TS_PASSWORD` ở bản mẫu); mật khẩu CSDL cũng vậy; không ghi vào file có commit, không đặt token trên dòng lệnh (`-H 'Authorization: …'`).
  - Xác thực của Schemathesis qua hook `@schemathesis.auth(refresh_interval=…)` với khoảng làm mới nhỏ hơn `expires_in` của bản ngắn nhất (bản mẫu: 240 giây, vì sprint5 hết hạn sau 300 giây và mặc định của công cụ cũng là 300 giây); hook in một dòng `[auth] token ok` ra stderr mỗi lần lấy token.
  - `redact.py` che JWT trong mọi file báo cáo trước khi ghi `schemathesis-report/`; còn JWT sau khi che thì thoát 1. Không commit HAR, ndjson, cassette nháp; cassette của lần chính thức chỉ bản đã che hay chỉ các ca lỗi.
- **Vì sao**: trang lỗi debug của hệ thống mẫu in lại header request, gồm `Authorization: Bearer <JWT>` của tài khoản quản trị, nên cassette và HAR chứa token dù Schemathesis đã lọc header (LFZ-03). Token cố định trên dòng lệnh hết hạn giữa chừng và lộ trong lịch sử lệnh.
- **Kiểm bằng**: máy: `run_tests.py` (thiếu biến là mã 2), `check_fuzz.py` FG-03, FG-04, FG-15 (quét mẫu JWT), CF-8, CF-9, Gitleaks ở CI; qa-reviewer CK-FZ-11, CK-FZ-20.
- **Hiệu lực**: Bắt buộc cho bí mật (C-39) và che token; Khuyến nghị cho cách làm
- **Nguồn**: C-39; quyết định chủ kit 47 (hook làm mới, che báo cáo); O tài liệu Schemathesis "API Authentication" (`refresh_interval`, mặc định 300 giây); K lần thăm dò 2026-12-24

## 3. Phạm vi và cấu hình fuzz

### FZ-06. Phạm vi là danh sách operation đã duyệt, chọn bằng một tham số lọc; máy so tập chọn với tập phạm vi
- **Quy tắc**:
  - `fuzz/scope.json` ghi danh sách operation (`METHOD /path`) trong phạm vi theo từng bản và biểu thức chọn; HITL #0 duyệt.
  - Phạm vi chọn bằng **một** tham số lọc (`--include-path-regex` hay `--include-name`); không kết hợp nhiều loại `--include-*`, vì Schemathesis gộp các loại khác nhau bằng HOẶC (LFZ-04).
  - Máy kiểm so **tập** operation đã chọn (từ báo cáo) với tập phạm vi, không chỉ so số lượng.
- **Vì sao**: bộ lọc mở rộng ngoài ý hay chọn 0 operation vẫn cho lần chạy trông bình thường (FG-01, FG-02).
- **Kiểm bằng**: máy: `check_fuzz.py` FG-01, FG-02, CF-1; Schemathesis thoát 2 khi 0 operation khớp → `run-error`; qa-reviewer CK-FZ-05, CK-FZ-10.
- **Hiệu lực**: Khuyến nghị
- **Nguồn**: K lần thăm dò 2026-12-24 (thử lọc)

### FZ-07. Cấu hình cố định đọc từ `scope.json`: seed, `-n`, `--checks all`, đủ bốn pha, `--workers 1`; không tham số tự do; lần chính thức không dùng `--max-time`
- **Quy tắc**:
  - Script dựng lệnh Schemathesis từ `scope.json`: `--seed`, `-n` (`--max-examples`), `--checks all`, `--phases examples,coverage,fuzzing,stateful`, `--workers 1`, báo cáo `json` (nguồn của máy kiểm), `junit`, `vcr`; không nhận tham số Schemathesis tự do từ dòng lệnh.
  - Loại trừ check (`--exclude-checks`) hay bỏ pha chỉ khi quyết định đã ghi ở `fuzz-plan.md` và `scope.json`; máy kiểm so `command` trong báo cáo với lệnh mong đợi.
  - Nháp, chính thức và CI dùng cùng seed, cùng `-n`; khác `-n` là khác chữ ký.
  - `--max-time` chỉ cho khảo sát: số ca phụ thuộc tốc độ máy nên không tất định.
- **Vì sao**: tất định của Schemathesis chỉ có khi cùng digest, đặc tả, seed, `-n`, số worker, tài khoản và CSDL vừa seed (lần thăm dò: 42 = 42 chữ ký giữa hai lần); tham số trùng làm cấu hình thật khác cấu hình tưởng (LFZ-10).
- **Kiểm bằng**: máy: `check_fuzz.py` FG-05, FG-08 → FG-10; `compare_draft.py` (khác cấu hình là mã 2); qa-reviewer CK-FZ-10.
- **Hiệu lực**: Bắt buộc cho cùng `-n` giữa CI và lần chính thức (quyết định chủ kit 47); Khuyến nghị cho phần còn lại
- **Nguồn**: quyết định chủ kit 47; O tài liệu Schemathesis "CLI reference"; K lần thăm dò 2026-12-24

### FZ-08. Không dùng `--baseline` cho lần chính thức hay so nháp
- **Quy tắc**:
  - Lệnh của lần chính thức, lần nháp dùng để so và CI không có `--baseline`, `--baseline-update`, `--baseline-prune`.
  - So nháp / chính thức bằng chữ ký của hai báo cáo đầy đủ.
- **Vì sao**: lỗi đã chấp nhận không còn dừng operation nên Hypothesis khám phá tiếp đường khác; lần thăm dò cùng seed với baseline cho số ca khác, 14 chữ ký mới, 11 chữ ký không thấy lại (LFZ-05).
- **Kiểm bằng**: máy: `check_fuzz.py` FG-12, CF-2; qa-reviewer CK-FZ-10.
- **Hiệu lực**: Bắt buộc (quyết định chủ kit 47)
- **Nguồn**: quyết định chủ kit 47; K lần thăm dò 2026-12-24

### FZ-09. Operation chỉ nhận 4xx hay thiếu dữ liệu là chưa kiểm, không phải đạt
- **Quy tắc**:
  - Operation trong phạm vi có `valid_rates` accepted = 0, hay có tên trong cảnh báo `missing_test_data`, `missing_auth`, `low_valid_rate`, làm lần chạy `incomplete`.
  - Lần chạy vai `reference` cũng `incomplete` khi có `missing_auth` cho operation ngoài khảo sát hay khi không operation nào ngoài khảo sát có ca được nhận (FG-03).
  - Đồ án chọn một cách và ghi ở `fuzz-plan.md`: cấp dữ liệu thật cho operation đó (id có thật qua dữ liệu mẫu hay hook), hay loại operation khỏi phạm vi kèm lý do ở "Giới hạn đã biết".
- **Vì sao**: id ULID sinh mới mỗi lần seed nên Schemathesis gần như không đoán trúng; operation chỉ nhận 404 không chứng minh gì về logic phía sau (FG-06).
- **Kiểm bằng**: máy: `check_fuzz.py` FG-06; qa-reviewer CK-FZ-05.
- **Hiệu lực**: Khuyến nghị
- **Nguồn**: K lần thăm dò 2026-12-24 (8 operation sprint5 chỉ 404)

## 4. Thuộc tính

### FZ-10. Oracle của thuộc tính lấy từ requirement và câu trả lời; mô hình tham chiếu viết theo câu trả lời
- **Quy tắc**:
  - Mỗi `PR-n` ghi oracle trỏ AC hay `Qn` ở `fuzz-plan.md`; quy tắc chưa có câu trả lời (biên khoảng giá, cộng dồn số lượng, cách tính và làm tròn tổng tiền, so khớp tìm kiếm) là câu hỏi trước HITL #1.
  - Mô hình tham chiếu của state machine (PR-5) viết trong test theo câu trả lời; không đọc ngược từ phản hồi của hệ thống.
- **Vì sao**: oracle lấy từ hành vi quan sát thì thuộc tính luôn xanh; API giỏ hàng của hệ thống mẫu không trả trường tổng tiền, nên tổng là quy tắc nghiệp vụ phải hỏi.
- **Kiểm bằng**: qa-reviewer CK-FZ-02, CK-FZ-06; HITL #1.
- **Hiệu lực**: Bắt buộc cho ý chung (C-09); Khuyến nghị cho cách làm
- **Nguồn**: C-09; O tài liệu Hypothesis "Stateful tests"; K lần thăm dò 2026-12-24

### FZ-11. Lần chính thức chạy thuộc tính dưới profile `official` tất định; gọi API qua đích của `qa-targets.json`
- **Quy tắc**:
  - Profile `official` của Hypothesis: `derandomize=True`, `database=None`, `deadline=None`, `max_examples` và `stateful_step_count` cố định ghi ở `fuzz-plan.md`; nháp, chính thức và CI dùng cùng giá trị; settings in vào kết quả.
  - Test thuộc tính gọi API qua URL đọc từ `qa-targets.json` (qua `scripts/lib/`), không hard-code host.
  - Python chạy với stdout UTF-8 (`sys.stdout.reconfigure(encoding="utf-8")` hay `PYTHONUTF8=1`).
- **Vì sao**: ví dụ lưu ở database của Hypothesis từ lần trước làm lần chính thức khác lần nháp (FG-16); stdout cp1252 của Windows làm script lỗi khi in tiếng Việt hay ký tự đặc biệt (LFZ-08).
- **Kiểm bằng**: máy: `check_fuzz.py` CF-3 (profile), CF-4 (đích), FG-08, FG-16; qa-reviewer CK-FZ-12.
- **Hiệu lực**: Khuyến nghị
- **Nguồn**: O tài liệu Hypothesis "settings" (`derandomize`, `database`, `stateful_step_count`); K lần thăm dò 2026-12-24

### FZ-12. Thuộc tính bị skip là không kết luận; PR-5 chỉ khai cho bản có giỏ hàng
- **Quy tắc**:
  - pytest `skipped` hay `todo` cho test trong phạm vi làm lần chạy `incomplete`, không `passed`.
  - Thuộc tính chỉ áp cho một bản khai đúng bản đó trong `scope.json` (bản mẫu: PR-5 chỉ sprint5).
- **Vì sao**: bản with-bugs không có `/carts`; PR-5 tự skip trên bản đó và trông như xanh (FG-13; LFZ-11).
- **Kiểm bằng**: máy: `run_tests.py` (số test thu, skipped), `check_fuzz.py` FG-13, CF-10; qa-reviewer CK-FZ-12.
- **Hiệu lực**: Khuyến nghị
- **Nguồn**: quyết định chủ kit 47 (tách hai bản); K lần thăm dò 2026-12-24

## 5. Đối chứng âm

### FZ-13. Mỗi đối chứng âm đỏ đúng chỗ so với lần đối chứng cùng seed; proxy chỉ trong mạng compose, gỡ ở cuối
- **Quy tắc**:
  - NC-1 → NC-4 ([pipeline-api-fuzzing-schemathesis.md](pipeline-api-fuzzing-schemathesis.md) mục 4) mỗi ca chạy trong tiến trình con: seed lại, lần đối chứng (không phá), lần phá cùng seed.
  - NC Schemathesis (NC-1, NC-2) chỉ đạt khi hiệu tập chữ ký (phá − đối chứng) **bằng đúng** tập mong đợi ghi ở `fuzz-plan.md`; NC thuộc tính (NC-3, NC-4) chỉ đạt khi đỏ và ví dụ thu nhỏ mong đợi có trong đầu ra.
  - NC xanh hay đỏ sai chỗ làm lần chạy `failed`.
  - NC sửa bản sao tạm của đặc tả, không sửa `sut/downloads/`; proxy đột biến của NC-2 chạy trong mạng compose, không mở cổng ra máy, gỡ ở cuối kể cả khi lỗi; còn proxy sau lần chạy là `invalid-env`.
- **Vì sao**: bản with-bugs có lỗi thật nền, nên "có ST101" không chứng minh NC-2 đỏ đúng chỗ; proxy bắt rộng đỏ thêm chữ ký khác mà vẫn "đỏ" (LFZ-09).
- **Kiểm bằng**: máy: `run_tests.py` phần negative, `check_fuzz.py` FG-14, CF-5, CF-6; qa-reviewer CK-FZ-07, CK-FZ-13.
- **Hiệu lực**: Bắt buộc cho ý chung (C-02); Khuyến nghị cho cách làm
- **Nguồn**: C-02; K lần thăm dò 2026-12-24 (NC-1 → NC-4 đã thử)

## 6. Triage, so hai bản, lần chạy chính thức

### FZ-14. Triage theo chữ ký, năm loại; lệch đặc tả là câu hỏi, không phải bug
- **Quy tắc**:
  - Mỗi chữ ký trong phạm vi triage có một dòng ở `triage.md`: chữ ký, bản, loại (`real-bug`, `spec-drift`, `test-issue`, `noise`, `duplicate`), id ca VCR, lý do, liên kết BUG / Q.
  - Phạm vi triage là chữ ký của lần chạy Schemathesis vai `triage`, trừ operation ở `survey_operations` (pipeline mục 6.1); chữ ký của lần chạy vai `reference` và của operation khảo sát chỉ liệt kê ở báo cáo như bằng chứng đối chiếu hay khảo sát, không cần dòng triage.
  - `spec-drift` không gọi là bug khi chưa có câu trả lời; `noise` chỉ khi requirement không đòi kiểm đó, quyết định ghi ở HITL #3; `duplicate` trỏ chữ ký đại diện.
  - Lần nháp: mọi chữ ký trong phạm vi triage phải có dòng triage nháp; lần chính thức: chữ ký mới so với triage nháp làm lần chạy `failed` tới khi được xếp loại.
  - Trần 25 nhóm triage chi tiết; phần còn lại liệt kê.
- **Vì sao**: đặc tả của hệ thống mẫu sinh tự động từ chú thích, có lệch thật (ví dụ `oneOf` mơ hồ, operation `QUERY` không có route); gọi mọi lệch là bug thì báo cáo mất tin cậy.
- **Kiểm bằng**: máy: `run_tests.py` đối chiếu chữ ký của lần chạy vai `triage` với `triage.md` (chữ ký chưa xếp loại → `failed`), `check_docs.py` kiểm khuôn `triage.md`; qa-reviewer CK-FZ-15, CK-FZ-17; HITL #3.
- **Hiệu lực**: Khuyến nghị
- **Nguồn**: C-09; K kế hoạch đồ án và lần thăm dò 2026-12-24

### FZ-15. So hai bản chỉ trên giao operation; là bằng chứng phụ, không phải oracle
- **Quy tắc**:
  - `diff_versions.py` chỉ so trên giao các operation có ở cả hai đặc tả; chữ ký xếp `chỉ with-bugs`, `chỉ sprint5`, `cả hai`, `không so được` (operation không có ca được nhận ở một bản).
  - Kết quả ghi vào cột "bản" của triage; không đổi kết cục, không thay oracle; operation chỉ có ở một bản (bản mẫu: giỏ hàng) ghi rõ "không có đối chiếu".
- **Vì sao**: ở lần thăm dò, phần lớn khác biệt đến từ id số nguyên / ULID và operation chỉ có một bên, không phải lỗi cài sẵn; đọc khác biệt như oracle là kết luận sai.
- **Kiểm bằng**: máy: `diff_versions.py` (mã 0 luôn, 2 khi đầu vào sai); qa-reviewer CK-FZ-17.
- **Hiệu lực**: Bắt buộc (quyết định chủ kit 47)
- **Nguồn**: quyết định chủ kit 47; K lần thăm dò 2026-12-24

### FZ-16. Lần chạy chính thức do script kiểm cổng, môi trường, đặc tả; một lần; mã thoát của Schemathesis không là kết cục
- **Quy tắc**:
  - Chỉ executor-schemathesis chạy `run_tests.py <feature> --official`; script kiểm nhãn `Chốt HITL #0`, `#1`, `#2`, file quyết định đã commit, cây sạch (ghi SHA commit), digest, SHA-256 đặc tả rồi mới chạy.
  - Thứ tự cố định trên mỗi bản: seed → thuộc tính → seed → Schemathesis → che token → máy kiểm → đối chứng âm → gỡ proxy ([tooling-api-fuzzing-schemathesis.md](tooling-api-fuzzing-schemathesis.md) mục 4).
  - Mỗi lần chạy ghi báo cáo vào thư mục mới rỗng; máy kiểm đòi đúng một báo cáo JSON của lần chạy.
  - Kết cục do `run_tests.py` quyết từ báo cáo JSON, kết quả pytest và triage; Schemathesis thoát 1 trên bản có lỗi thật không làm lần chạy `failed` khi mọi chữ ký trong phạm vi triage đã được xếp loại.
  - Một lần chính thức cho mỗi phiên bản code; mọi lần chính thức đều vào RTM.
- **Vì sao**: lần chính thức là bằng chứng của kết luận; cổng chưa chốt, CSDL bẩn, báo cáo cũ hay chạy lại để lấy lần đẹp đều làm bằng chứng mất giá trị (C-48, C-49).
- **Kiểm bằng**: máy: `run_tests.py --official` (mã 2 khi cổng chưa mở, mã 3 khi môi trường sai), `check_fuzz.py` FG-17; qa-reviewer CK-FZ-16.
- **Hiệu lực**: Khuyến nghị
- **Nguồn**: C-48, C-49; cách làm cùng ý của topic `api-contract-pact` (CDC-18, không copy sang đồ án này); K lần thăm dò 2026-12-24

### FZ-17. Bug kèm `curl` tái hiện dựng từ cassette, nhắm `127.0.0.1`, token qua biến; không dùng `st replay`
- **Quy tắc**:
  - `repro.py` đọc cassette VCR theo id ca, đổi host trong mạng compose về đích cục bộ, thay header xác thực bằng biến `$TS_TOKEN`, in lệnh `curl`; bug-reporter chạy ≥ 2 lần trên bản vừa seed.
  - Bug ghi chữ ký, id ca, bản, digest, SHA-256 đặc tả, seed; thuộc tính đỏ ghi ví dụ thu nhỏ với id chuẩn hoá theo chỉ số danh mục.
  - Severity theo C-16, không hạ vì là hệ thống mẫu.
- **Vì sao**: `st replay` đọc crash file lưu trong container, mất khi chạy `--rm` (LFZ-06); lệnh `curl` Schemathesis in ra có host của mạng compose và header đã lọc, không chạy được từ máy.
- **Kiểm bằng**: máy: `repro.py` (0 tái hiện, 1 không); qa-reviewer CK-FZ-20.
- **Hiệu lực**: Khuyến nghị
- **Nguồn**: C-16; K lần thăm dò 2026-12-24

### FZ-18. Cổng được ủy quyền thì có review khởi động của project-manager trước lần chính thức
- **Quy tắc**:
  - Có cổng nào ghi dạng ủy quyền ở bảng "Cổng ủy quyền" của `q-and-a.md` thì `reviews/pm/<yyyymmdd>-kickoff.md` của project-manager nên có trước bước 4: soát phạm vi, rủi ro, quyết định ủy quyền (ai được ủy quyền cổng nào, giới hạn).
  - Thiếu review đó thì orchestrator báo người duyệt trước khi giao bước 4 và ghi lý do bỏ ở `docs/ai-log.md`; báo cáo đóng đợt trỏ review đó hay nêu việc bỏ.
- **Vì sao**: cổng ủy quyền bỏ người duyệt khỏi đường chạy; không có review khởi động thì lúc đóng đợt không có gì để đối chiếu quyết định ủy quyền (bài học đồ án C số 12).
- **Kiểm bằng**: orchestrator (bảng chạy tiếp, pipeline mục 8.2); qa-reviewer CK-FZ-18. Máy không kiểm: `run_tests.py` chỉ kiểm nhãn cổng, không kiểm review khởi động.
- **Hiệu lực**: Khuyến nghị (bài học của một đồ án; mức Bắt buộc chờ quyết định của chủ kit ở BL-83)
- **Nguồn**: C bài học 12 ([sources-core.md](sources-core.md) mục 2.16); BACKLOG BL-83 (chỉ ở kit)

## Đã bỏ

Chưa có quy tắc bỏ.

## Nguồn

- Quyết định chủ kit 47 (phạm vi tách hai bản, script Python cho code mẫu, bản ghim, hook làm mới token, báo cáo JSON làm nguồn máy kiểm, che báo cáo, CI cùng `-n`, không `--baseline`); C bài học 12 cho FZ-18.
- Tài liệu Schemathesis, Hypothesis, uv, văn bản giấy phép Toolshop: nguồn O đọc 2026-12-25 ([sources-core.md](sources-core.md) mục 2.17).
- Hành vi của hệ thống mẫu, bẫy của Schemathesis và của Python trên Windows: lần thăm dò của topic 2026-12-24 (K, ý của kit).
- Hiệu lực: FZ-01 theo C-47; phần chung của FZ-10, FZ-13 theo C-09, C-02; phần Bắt buộc của FZ-02, FZ-05, FZ-07, FZ-08, FZ-15 theo quyết định chủ kit 47 hay C-39; còn lại Khuyến nghị tới khi đồ án thật dùng.
