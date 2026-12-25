# Bài học riêng fuzz API (lessons-learned-api-fuzzing-schemathesis)

Các sự cố đã xảy ra mà bài học chỉ đúng với fuzz API bằng Schemathesis và kiểm thử dựa trên thuộc tính bằng Hypothesis, mỗi sự cố một mã `LFZ-nn`.

- **Số mục**: 12 (`LFZ-01` → `LFZ-12`), theo ngày xảy ra
- **Bài học chung**: [lessons-learned-core.md](lessons-learned-core.md) (quy ước, vòng đưa bài học về kit)
- **Topic nền**: không có
- **Dùng khi**: qa-reviewer, test-design, script-gen-schemathesis, executor-schemathesis đọc trước khi làm

## Quy ước

- Cùng quy ước với [lessons-learned-core.md](lessons-learned-core.md) mục "Quy ước"; mã `LFZ-nn` theo ngày xảy ra, cấp lúc đưa bài học về kit (luật số ở [doc-standard-core.md](doc-standard-core.md) mục 9).
- Dòng **Quy tắc liên quan** trích quy tắc bằng mã (`C-nn`, `FZ-nn` ở [rules-api-fuzzing-schemathesis.md](rules-api-fuzzing-schemathesis.md)); "chưa" là bài học chưa thành quy tắc.
- Sự cố thật đã có mã ở core hay ở topic khác không cấp mã mới; mục 2 trỏ mã cũ.
- LFZ-01 → LFZ-12 là sự cố gặp thật trong lần thăm dò của topic (2026-12-24, hai bản Toolshop, Schemathesis 4.36.5, Hypothesis 6.178.0), trước đồ án thật; hiệu lực của quy tắc sinh ra từ đó là Khuyến nghị tới khi đồ án dùng.
- Bẫy chưa xảy ra không thành bài học, nằm ở quy tắc và ở [pipeline-api-fuzzing-schemathesis.md](pipeline-api-fuzzing-schemathesis.md) mục 6.4.

## 1. Tổng hợp

| Mã | Ngày | Việc | AI đóng góp | Sai sót / rủi ro phát hiện | Kiểm soát của người | Lần sau soi chỗ nào |
|---|---|---|---|---|---|---|
| LFZ-01 | 2026-12-24 | Dựng nginx đứng trước API php-fpm của hệ thống mẫu | Dùng ảnh web của hệ thống mẫu như compose gốc | Ảnh chỉ có arm64: trên máy amd64 chạy bằng giả lập (`uname -m` = `aarch64`), trên runner CI cần QEMU | Đọc kiến trúc ảnh; thay bằng nginx chính thức với cấu hình fastcgi tự viết, so 42 = 42 chữ ký | Ảnh nào của bộ chỉ có một kiến trúc (FZ-02) |
| LFZ-02 | 2026-12-24 | Seed lại CSDL trước lần chạy | Chỉ chạy `migrate:fresh --seed` | `GET /brands` vẫn trả id cũ, `GET /brands/<id cũ>` vẫn 200 trong khi bảng đã có id mới: API cache phản hồi phía máy chủ | Đọc thẳng CSDL; thêm `cache:clear` vào lệnh seed | Lệnh seed có xoá cache không (FZ-04) |
| LFZ-03 | 2026-12-24 | Đọc cassette VCR, HAR của lần chạy | Tin Schemathesis đã lọc header `Authorization` | Trang lỗi debug 500 / 415 in lại header request, gồm JWT quản trị: 9 tương tác (with-bugs), 58 (sprint5) | Quét mẫu JWT trên báo cáo; viết `redact.py`; sau che còn 0 | Báo cáo sẽ commit đã che token chưa (FZ-05) |
| LFZ-04 | 2026-12-24 | Chọn phạm vi bằng hai bộ lọc khác loại | `--include-path-regex ^/brands` cùng `--include-method GET` | Chọn 35/57 operation (hợp 6 và 32), không phải giao | Đếm operation đã chọn; đổi sang một biểu thức | Phạm vi chọn bằng một tham số lọc không; máy so tập không (FZ-06) |
| LFZ-05 | 2026-12-24 | Thử `--baseline` làm cổng của lỗi đã biết | Ghi baseline rồi chạy lại cùng seed | 35 lỗi đã biết, 14 mới, 11 không thấy lại; số ca 1 227 ≠ 1 241: lỗi đã biết không dừng operation nên Hypothesis đi đường khác | So hai lần đầy đủ cùng seed; bỏ baseline khỏi lần chính thức | Lệnh có `--baseline` không (FZ-08) |
| LFZ-06 | 2026-12-24 | Tái hiện một ca lỗi | Dùng `st replay <id>` theo gợi ý của Schemathesis | `st replay` đọc crash file lưu trong container, mất khi chạy `--rm` | Viết `repro.py` đọc cassette, đổi host về `127.0.0.1`, token qua biến; ca 500 tái hiện đúng | Bug có `curl` chạy được từ máy không (FZ-17) |
| LFZ-07 | 2026-12-24 | Chạy sprint5 quá 5 phút | Để hook dùng khoảng làm mới mặc định | Token sprint5 hết hạn sau 300 giây, bằng mặc định làm mới của Schemathesis; ca sau mốc hết hạn có thể nhận 401 | Đặt `refresh_interval=240`; lần 330 giây có 2 lần lấy token, không có đợt 401 | Khoảng làm mới nhỏ hơn `expires_in` của bản ngắn nhất không (FZ-05) |
| LFZ-08 | 2026-12-24 | Chạy script Python in tiếng Việt trên Windows | Dùng `print` mặc định | stdout cp1252 ném `UnicodeEncodeError` với chữ có dấu và ký tự `→` | Đặt `sys.stdout.reconfigure(encoding="utf-8")` đầu mỗi script | Script có đặt stdout UTF-8 không (FZ-11) |
| LFZ-09 | 2026-12-24 | Viết proxy đột biến cho NC-2 | Biểu thức `^/brands/[^/]+$` cho path cần phá | Proxy phá cả `/brands/search`, thêm chữ ký `ST101 GET /brands/search`; NC vẫn "đỏ" | So hiệu tập chữ ký với tập mong đợi; loại path chữ cố định cùng cấp | NC đạt bằng hiệu tập đúng bằng tập mong đợi không (FZ-13) |
| LFZ-10 | 2026-12-24 | Chạy NC-1 với một check | Thêm `--checks response_schema_conformance` vào script đã có `--checks all` cứng | Hai tham số cùng có mặt, lần chạy chạy mọi check; cấu hình thật khác cấu hình tưởng | Đọc `command` trong báo cáo; script dựng lệnh từ cấu hình, cấm tham số tự do | `command` của báo cáo khớp lệnh mong đợi không (FZ-07) |
| LFZ-11 | 2026-12-24 | Đối chiếu phạm vi kế hoạch với bản with-bugs | Kế hoạch đặt giỏ hàng và PR-5 trên with-bugs; số operation của kế hoạch là của sprint5 | Bản with-bugs không có `/carts` (đặc tả và route); PR-5 tự skip, trông như xanh; with-bugs là OpenAPI 3.0.0, 57 operation | Đếm operation, gọi `POST /carts` (404); tách phạm vi hai bản, chủ kit duyệt | Mọi operation của kế hoạch có ở bản được test không; skip có tính là không kết luận không (FZ-12) |
| LFZ-12 | 2026-12-24 | So tất định hai lần chạy cùng seed | Chạy hai lần liền, không seed lại giữa hai lần | Chữ ký khác nhau (vd `ST401 DELETE /brands/{brandId}` có ở lần đầu, mất ở lần sau): trạng thái CSDL là đầu vào | Seed lại và xoá cache trước mỗi lần; 42 = 42, 65 = 65 chữ ký | Lần chạy dùng để so có seed lại ngay trước không (FZ-04) |

## 2. Bài học đã có mã, áp cho topic này

| Mã | Nội dung | Áp ở topic này |
|---|---|---|
| LPW-08 | Oracle luôn đúng hay luôn sai mà không ai thấy | Mỗi phần xanh có NC đã đỏ đúng chỗ (FZ-13) |
| LC-15 | Lần chạy thử đè kết quả thật | `--draft` ghi hồ sơ nháp riêng, chỉ executor-schemathesis chạy `--official` (FZ-16) |
| LC-19 | Severity bị hạ vì là hệ thống demo | Severity theo C-16, không hạ vì hệ thống mẫu (FZ-17) |
| LDB-02 | Lần dựng trông như xong dù thiếu một phần | `stack.py up` kiểm healthy, digest từng container và SHA-256 của `GET /docs`, không chỉ mã thoát của compose |
| LCDC-16 | Máy chủ file thô trả 503 làm job CI đỏ | `fetch_sources.py` thử lại 5xx, 429, lỗi mạng; sai SHA-256 không thử lại (FZ-03) |
| LCDC-17 | Quan sát ngoài phạm vi bị ghi như cải tiến | Route ngoài đặc tả đáng ngờ ghi ở "Ứng viên bug ngoài phạm vi" của `fuzz-plan.md` |

## 3. Chi tiết

### LFZ-01. Ảnh web của hệ thống mẫu chỉ có arm64

- **Chuyện xảy ra**: compose gốc của hệ thống mẫu dùng ảnh web riêng làm nginx trước API php-fpm. Trên máy amd64, container chạy được nhưng bằng giả lập (`uname -m` trả `aarch64`, 82–89 MiB).
- **Phát hiện**: đọc danh sách kiến trúc của ảnh trên Docker Hub; ảnh chỉ có một tag và một kiến trúc.
- **Xử lý**: thay bằng ảnh nginx chính thức đa kiến trúc (16,6 MiB) với cấu hình fastcgi chuẩn tự viết; chữ ký fuzz giống hệt (42 = 42).
- **Bài học**: ảnh của hệ thống mẫu có thể chỉ dựng cho một kiến trúc; chạy giả lập thì chậm và CI cần thêm QEMU. Kiểm kiến trúc lúc ghim digest.
- **Quy tắc liên quan**: FZ-02
- **Nguồn**: K lần thăm dò của topic 2026-12-24

### LFZ-02. Cache phản hồi `GET` trả id cũ sau khi seed lại

- **Chuyện xảy ra**: sau `migrate:fresh --seed`, `GET /brands` vẫn trả danh sách id cũ và `GET /brands/<id cũ>` vẫn 200, trong khi bảng `brands` đã có id mới. Phản hồi có `Cache-Control: max-age=120, public` và cache phía máy chủ.
- **Phát hiện**: đọc thẳng bảng trong MariaDB và so với phản hồi API.
- **Xử lý**: lệnh seed thêm `php artisan cache:clear`.
- **Bài học**: "CSDL vừa seed" chưa đủ khi ứng dụng có cache; lệnh seed của bộ phải đưa cả ứng dụng về trạng thái biết trước.
- **Quy tắc liên quan**: FZ-04
- **Nguồn**: K lần thăm dò của topic 2026-12-24

### LFZ-03. Trang lỗi debug làm lộ JWT trong báo cáo

- **Chuyện xảy ra**: cassette VCR và HAR của lần chạy chứa JWT của tài khoản quản trị, dù header `Authorization` của request đã được Schemathesis ghi là `[Filtered]`.
- **Phát hiện**: quét mẫu JWT trên báo cáo: trang lỗi HTML của Laravel ở phản hồi 500 / 415 in lại header request (with-bugs 9 tương tác của `GET /products/{id}/related`; sprint5 58 tương tác).
- **Xử lý**: `redact.py` che JWT trong mọi file báo cáo (sau che còn 0 chỗ); không commit HAR, ndjson; cassette chính thức chỉ bản đã che.
- **Bài học**: bộ lọc của công cụ chỉ che chỗ nó biết; thân phản hồi có thể in lại bí mật. Đây vừa là phát hiện (lộ thông tin khi lỗi) vừa là rủi ro rò bí mật khi commit báo cáo.
- **Quy tắc liên quan**: FZ-05
- **Nguồn**: K lần thăm dò của topic 2026-12-24

### LFZ-04. Các bộ lọc `--include-*` khác loại gộp bằng HOẶC

- **Chuyện xảy ra**: lọc `--include-path-regex ^/brands` chọn 6/57 operation, `--include-method GET` chọn 32/57; dùng cả hai chọn 35/57.
- **Phát hiện**: đếm operation đã chọn trong báo cáo.
- **Xử lý**: phạm vi viết bằng một biểu thức (`^/(products|brands|categories)`, đúng 20/57); máy kiểm so tập chọn với danh sách phạm vi.
- **Bài học**: không suy luận cách kết hợp bộ lọc từ tên tham số; đo tập chọn thật.
- **Quy tắc liên quan**: FZ-06
- **Nguồn**: K lần thăm dò của topic 2026-12-24

### LFZ-05. `--baseline` đổi đường khám phá

- **Chuyện xảy ra**: lần `--baseline-update` ghi 46 mục (đúng 42 chữ ký như lần thường). Chạy lại cùng seed với baseline: báo 35 lỗi đã biết, 14 mới, 11 không thấy lại, thoát 1, số ca 1 227 thay vì 1 241.
- **Phát hiện**: so số ca và chữ ký với lần không baseline.
- **Xử lý**: không dùng baseline cho lần chính thức hay so nháp; so bằng chữ ký của báo cáo đầy đủ.
- **Bài học**: baseline làm lỗi đã biết không dừng operation, nên Hypothesis khám phá tiếp và lần chạy không còn tất định so với lần không baseline.
- **Quy tắc liên quan**: FZ-08
- **Nguồn**: K lần thăm dò của topic 2026-12-24

### LFZ-06. `st replay` không dùng được khi container chạy `--rm`

- **Chuyện xảy ra**: stdout của Schemathesis gợi ý `st replay <id>` để tái hiện; lệnh cần crash file lưu trong container, đã mất vì container chạy `--rm`. Lệnh `curl` công cụ in ra có host `http://web` của mạng compose và header đã lọc.
- **Phát hiện**: chạy thử `st replay` từ container mới.
- **Xử lý**: `repro.py` đọc cassette theo id ca, đổi host về `127.0.0.1`, thay header bằng biến `$TS_TOKEN`, in `curl`; ca 500 và ca `POST` có thân đều tái hiện đúng.
- **Bài học**: cách tái hiện phải đọc từ báo cáo đã lưu, không từ trạng thái của container đã gỡ.
- **Quy tắc liên quan**: FZ-17
- **Nguồn**: K lần thăm dò của topic 2026-12-24

### LFZ-07. Token 300 giây bằng đúng khoảng làm mới mặc định

- **Chuyện xảy ra**: bản sprint5 cấp token `expires_in` 300 giây (with-bugs 15 600 000 giây). Khoảng làm mới mặc định của hook Schemathesis cũng là 300 giây, nên token có thể hết hạn trước lần làm mới.
- **Phát hiện**: đọc `expires_in` của hai bản và tài liệu xác thực của Schemathesis.
- **Xử lý**: `refresh_interval=240`; lần chạy 330 giây có 2 dòng `[auth] token ok`, tỉ lệ 401 sau giây 300 không tăng (401 còn lại là ca cố ý thiếu xác thực).
- **Bài học**: khoảng làm mới đặt theo bản có token ngắn nhất, nhỏ hơn hẳn `expires_in`; hook in một dòng mỗi lần lấy token để máy đếm.
- **Quy tắc liên quan**: FZ-05
- **Nguồn**: K lần thăm dò của topic 2026-12-24; O tài liệu Schemathesis "API Authentication"

### LFZ-08. stdout cp1252 của Python trên Windows

- **Chuyện xảy ra**: script tóm tắt in chữ có dấu và ký tự `→`, Python ném `UnicodeEncodeError`.
- **Phát hiện**: lỗi khi chạy script trên Git Bash, Windows.
- **Xử lý**: đầu mỗi script đặt `sys.stdout.reconfigure(encoding="utf-8")` (hay chạy với `PYTHONUTF8=1`).
- **Bài học**: code mẫu Python của kit chạy trên Windows và Linux; mã hoá stdout đặt tường minh.
- **Quy tắc liên quan**: FZ-11
- **Nguồn**: K lần thăm dò của topic 2026-12-24

### LFZ-09. Proxy đột biến bắt rộng làm NC-2 đỏ sai chỗ

- **Chuyện xảy ra**: bản đầu của proxy NC-2 trả 500 cho `GET` khớp `^/brands/[^/]+$`, bắt cả `/brands/search`; lần phá thêm hai chữ ký thay vì một.
- **Phát hiện**: so tập chữ ký của lần phá với lần đối chứng.
- **Xử lý**: biểu thức loại path chữ cố định cùng cấp; luật đạt của NC là hiệu tập (phá − đối chứng) bằng đúng tập mong đợi.
- **Bài học**: "NC đỏ" chưa chứng minh gác đúng; phải đỏ đúng chỗ và chỉ ở chỗ đó, so với lần đối chứng vì bản có lỗi thật nền.
- **Quy tắc liên quan**: FZ-13
- **Nguồn**: K lần thăm dò của topic 2026-12-24

### LFZ-10. Tham số `--checks` trùng làm lần chạy chạy mọi check

- **Chuyện xảy ra**: script chạy NC-1 đã có `--checks all` cứng; thêm `--checks response_schema_conformance` cho NC-1 thì lần chạy vẫn chạy mọi check.
- **Phát hiện**: đọc trường `command` trong báo cáo JSON.
- **Xử lý**: script dựng lệnh từ cấu hình của từng phần, không nối tham số; máy kiểm so `command` với lệnh mong đợi.
- **Bài học**: cấu hình thật của công cụ là cấu hình nó ghi lại, không phải cấu hình người viết tưởng.
- **Quy tắc liên quan**: FZ-07
- **Nguồn**: K lần thăm dò của topic 2026-12-24

### LFZ-11. Phạm vi của kế hoạch không có ở bản được chọn

- **Chuyện xảy ra**: kế hoạch đặt giỏ hàng (`/carts/*`) và PR-5 trên bản with-bugs và ghi "OpenAPI 3.2.0, 57 path, 81 operation". Bản with-bugs không có giỏ hàng; con số là của sprint5 (with-bugs: OpenAPI 3.0.0, 41 path, 57 operation).
- **Phát hiện**: đếm operation của hai đặc tả; `POST /carts` trên with-bugs trả 404, danh sách route không có `cart`. PR-5 viết cho with-bugs tự skip.
- **Xử lý**: tách phạm vi hai bản (triage danh mục trên with-bugs, giỏ hàng trên sprint5), chủ kit duyệt (quyết định chủ kit 47); skip của PR-5 tính là không kết luận.
- **Bài học**: phạm vi viết từ tài liệu phải đối chiếu với đặc tả và route của đúng bản được test trước khi duyệt; test tự skip không phải test xanh.
- **Quy tắc liên quan**: FZ-12
- **Nguồn**: K lần thăm dò của topic 2026-12-24

### LFZ-12. Hai lần chạy cùng seed khác nhau khi không seed lại

- **Chuyện xảy ra**: hai lần chạy liền nhau trên with-bugs, cùng seed, cùng `-n`, không seed lại giữa hai lần, cho tập chữ ký khác nhau (vd `ST401 DELETE /brands/{brandId}` có ở lần đầu, mất ở lần sau).
- **Phát hiện**: so tập chữ ký hai lần.
- **Xử lý**: seed lại và xoá cache trước mỗi lần; khi đó with-bugs 42 = 42, sprint5 65 = 65 chữ ký, số lỗi theo từng mã giống hệt.
- **Bài học**: fuzz bằng tài khoản ghi dữ liệu làm trạng thái CSDL thành đầu vào của lần sau; tất định cần CSDL biết trước, không chỉ seed của công cụ.
- **Quy tắc liên quan**: FZ-04
- **Nguồn**: K lần thăm dò của topic 2026-12-24

## Nguồn

- Mục 1, 3: lần thăm dò của topic 2026-12-24 (K, ý của kit): Toolshop release 2.5 (`sprint5-with-bugs`, `sprint5`), Schemathesis 4.36.5 bằng ảnh ghim digest, Hypothesis 6.178.0, pytest 9.2.0, httpx 0.29.0, Python 3.12, Docker Desktop trên Windows.
- Mục 2: [lessons-learned-core.md](lessons-learned-core.md), `lessons-learned-web-api-playwright.md`, `lessons-learned-database-sql.md`, `lessons-learned-api-contract-pact.md` của kit.
