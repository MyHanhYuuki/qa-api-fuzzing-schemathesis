# Review: test-design, toolshop-catalog-cart

Biên bản review bước 1 (test-design) của feature toolshop-catalog-cart, soát độc lập trước HITL #1.

- **Ngày · Reviewer**: 2026-12-25 · qa-reviewer
- **Phiên bản soát**: chưa commit
- **Kết luận**: Cần sửa
- **Số phát hiện**: Nghiêm trọng 0, Lớn 6, Nhỏ 10, Nghi ngờ 2
- **Phạm vi · Nguồn đối chiếu**: `requirement/requirement.md`, `spec-review.md`, `viewpoint.csv`, `fuzz-plan.md` mục 1 → 3, `q-and-a.md` mục "Bước 1", `intake.md`; `qa-targets.json`, `docker-compose.yml`, `sut/sources.json`; checklist CK-REQ, CK-TD, CK-FZ-01, 02, 03, 19

Lý do kết luận: không có lỗi làm hỏng các bước sau, nhưng còn 6 phát hiện Lớn: oracle của PR-6 (tìm kiếm) và một mệnh đề của PR-3 chưa có nguồn hay còn dựa vào hành vi quan sát của sprint5, thiếu hai câu hỏi cho lệch đã thấy, và chưa có luật xử lý khi thuộc tính đỏ trên bản đối chiếu sprint5.

## Phạm vi và cách kiểm (đã chạy / mở / đo những gì)

- Đọc các đầu ra bước 1 nêu trên; đối chiếu với pipeline mục 4 "Bước 1" và "Hai bản".
- Đặc tả đã tải: tính SHA-256 hai file ở `sut/downloads/specs/`, khớp `sut/sources.json`; đếm operation (with-bugs 57, sprint5 88 kể cả `QUERY`); liệt kê operation khớp `^/(products|brands|categories|carts)` và cờ `security` của từng bản.
- `GET /docs` trên `127.0.0.1:8091`, `127.0.0.1:8092`: thân JSON bằng đúng đặc tả đã tải của bản tương ứng.
- Khoảng 30 request `GET` chỉ đọc tới hai đích trên (danh sách sản phẩm mọi trang, `is_rental=true`, `/categories/tree`, `/products/search` với `q` = `pliers`, `sa`, `s`, `end`, `head`, `thin`, `set`, `5m`, `cra`, `exc`, `with`, `shock`, `sledgehammer`). Không `POST`, `PUT`, `DELETE`, không chạy Schemathesis.
- Câu hỏi trong `q-and-a.md` còn Open là đúng thiết kế (trả lời ở HITL #1); biên bản không tính việc chưa có câu trả lời là phát hiện.

## Checklist (mục 5: mã CK, Đạt / Không đạt + bằng chứng)

| Mã | Kết quả | Bằng chứng |
|---|---|---|
| CK-REQ-01 | Đạt | AC-1 → AC-8 đúng dạng `- **AC-n**: …`, mỗi AC một ý |
| CK-REQ-02 | Đạt | AC đo được trên phản hồi API; nguồn ghi ở đầu file (chủ đồ án vai PM, từ đặc tả và giao diện công khai) |
| CK-REQ-03 | Không đạt | Phạm vi tìm kiếm với sản phẩm cho thuê và quyền ghi danh mục không có câu hỏi (A-01, B-01) |
| CK-TD-01 | Đạt | Mọi AC có viewpoint; AC-7 để quy tắc khớp cho Q12, AC-3 đầu mút cho Q2 |
| CK-TD-02 | Không đạt | Quan sát `O-xx` tách khỏi yêu cầu ở `spec-review.md` mục 2, nhưng đề xuất Q12 và định nghĩa "từ" của PR-6 chép hành vi sprint5 (D-01); hành vi tìm kiếm trả sản phẩm cho thuê chưa thành câu hỏi (A-01) |
| CK-TD-03 | Đạt | Viewpoint phủ thuộc tính, state machine, operation, xác thực, so hai bản, đối chứng âm; VP-12, VP-13 ngoài phạm vi kèm lý do |
| CK-TD-04 | Không áp | Topic API, không có luồng màn hình; luồng giỏ hàng nằm ở PR-5 (state machine) |
| CK-TD-05 | Không áp một phần | Không có trang; kiểm soát truy cập API ở VP-08 (AC-5), còn thiếu `POST`, `PUT` (B-01) |
| CK-TD-06 | Không áp | Một vai fuzz (Q1); không có ma trận vai × trang |
| CK-TD-07 | Không đạt | Câu hỏi có bối cảnh, đề xuất, ảnh hưởng; đề xuất Q8, Q7 lấy hành vi API làm nguồn đúng (D-04) |
| CK-TD-08 | Đạt | Theo C-09 chưa ghi bug trước câu trả lời; lệch đã thấy nằm ở `O-01` → `O-07` |
| CK-TD-09 | Đạt | `priority` high cho thuộc tính và operation triage, low cho khảo sát giỏ hàng và ngoài phạm vi |
| CK-TD-10 | Không áp (Khuyến nghị) | Khám phá là đọc đặc tả và `GET` theo ngân sách, không phải phiên khám phá; ghi chép ở `spec-review.md` mục 2 |
| CK-FZ-01 | Không đạt | Liệt kê theo bản có `security`; thiếu `GET /categories/tree/{categoryId}` của sprint5 và chưa ghi "không có đối chiếu" (C-01) |
| CK-FZ-02 | Không đạt | Phần câu hỏi: thiếu A-01, B-01. Phần câu trả lời (Q1, Q3, Q4 và các câu khác): chờ HITL #1, đúng thiết kế |
| CK-FZ-03 | Đạt | Bảng phủ operation × 7 loại kiểm ở `spec-review.md` mục 3; ô "Xác thực" ghi lý do; `POST /products` ghi khảo sát; route ngoài đặc tả ở `fuzz-plan.md` mục 7. Góp ý nhỏ ở B-05 |
| CK-FZ-19 | Đạt | `qa-targets.json` chỉ `127.0.0.1`; compose chỉ mở `127.0.0.1:${TS_API_PORT}`, MariaDB không mở cổng; nginx chính thức ghim digest thay ảnh web arm64; `sut/sources.json` có URL theo commit `9e7736c3` và SHA-256 (khớp file đã tải); `GET /docs` khớp; `/sut/downloads/` trong `.gitignore`, repo chưa có commit; giấy phép ghi ở compose và sources. Góp ý nhỏ về tag ở D-05 |

## A. Phát hiện mới (đã kiểm chứng trên sản phẩm thật)

| # | Vấn đề | Bằng chứng | Mức | Đề xuất |
|---|---|---|---|---|
| A-01 | Tìm kiếm trả cả sản phẩm cho thuê, trong khi PR-6 chọn từ khoá từ "tên sản phẩm không cho thuê" và không nói tập kỳ vọng có gồm sản phẩm cho thuê không. Đề xuất Q10 ("sản phẩm cho thuê chỉ hiện khi `is_rental=true`") chỉ nói về lọc danh sách. Lệch này chưa thành câu hỏi; nếu tập kỳ vọng lấy từ `GET /products` mặc định (không có sản phẩm cho thuê), PR-6 có thể đỏ hay xanh vì một quy ước tự đặt | `GET /products/search?q=cra` trả `Crane`, `q=exc` trả `Excavator` trên cả 8091 và 8092; `fuzz-plan.md` mục 3 dòng PR-6 | Lớn | Thêm quan sát `O-12` và câu hỏi blocking: tìm kiếm có trả sản phẩm cho thuê không. Ghi rõ ở PR-6 tập kỳ vọng lấy từ đâu (danh sách mặc định cộng `is_rental=true`, hay chỉ danh sách mặc định) theo câu trả lời |

## B. Thiếu sót

| # | Vấn đề | Bằng chứng | Mức | Đề xuất |
|---|---|---|---|---|
| B-01 | `POST`, `PUT` của products, brands, categories không khai `security` ở cả hai bản, trong khi bối cảnh requirement ghi quản trị viên thêm, sửa qua API và AC-5 chỉ nói `DELETE`. Lệch giữa đặc tả và requirement đã được ghi ở `spec-review.md` mục 1 nhưng không thành câu hỏi | `spec-review.md` mục 1 gạch đầu dòng đầu; đặc tả: 6 operation ghi của with-bugs, 9 của sprint5 (kể cả `PATCH`) không có `security`; `requirement.md` mục "Bối cảnh", AC-5 | Lớn | Thêm câu hỏi: ghi danh mục không có token có được nhận không. Câu trả lời quyết định có mở rộng AC-5 hay ghi `spec-drift`; không kiểm bằng `POST` ở bước 1 |
| B-02 | PR-6 đòi "mọi sản phẩm có tên như vậy đều có trong kết quả" nhưng chiến lược không đọc các trang của `/products/search`; kết quả tìm kiếm phân trang 9 dòng, và đặc tả with-bugs không khai `page` cho `/products/search`. Ảnh hưởng của Q14 chỉ ghi PR-2, PR-3. Đọc một trang thì từ khoá ngắn sẽ đỏ vì thiếu kết quả ở trang sau, không phải vì lỗi | `q=s`: with-bugs 22 kết quả, `last_page` 3; sprint5 41, `last_page` 5; `q-and-a.md` Q14 cột "Ảnh hưởng"; `fuzz-plan.md` mục 3 dòng PR-6 | Lớn | PR-6 đọc mọi trang 1 → `last_page` của tìm kiếm; thêm PR-6 vào cột ảnh hưởng của Q14 và ghi phạm vi câu hỏi gồm `/products/search` |
| B-03 | Mệnh đề "mỗi trang ≤ `per_page`, trang không cuối đủ `per_page`" của PR-3 không có trong AC-6, Q13 hay Q14 | `requirement.md` AC-6 chỉ đòi hợp đúng `total` và không trùng; `fuzz-plan.md` mục 3 dòng PR-3 | Lớn | Hoặc bỏ mệnh đề, hoặc thêm vào Q14 (hay câu mới) để người duyệt chốt; không để thuộc tính đỏ trên mệnh đề không có oracle (C-09) |
| B-04 | Cột `source` của viewpoint thiếu câu hỏi mà thuộc tính dùng: VP-03 thiếu Q13, VP-05 thiếu Q11 | `viewpoint.csv` VP-03, VP-05; `fuzz-plan.md` mục 3 PR-3 (Q13, Q14), PR-7b (Q10, Q11) | Nhỏ | Bổ sung để truy vết khớp |
| B-05 | Bảng phủ chỉ lập cho with-bugs; sprint5 (19 operation `reference`, 6 giỏ hàng khảo sát, PR-5) chỉ ghi ở một gạch đầu dòng. Ô "Thuộc tính" để "—" cho `GET /products/{productId}`, `/related` không ghi lý do | `spec-review.md` mục 3 | Nhỏ | Thêm một bảng gọn cho sprint5 (hay một dòng cho nhóm giỏ hàng), ghi lý do ở ô "—" (vd không có AC cho `related`, O-10 chỉ quan sát) |

## C. Không nhất quán giữa các file

| # | Vấn đề | Bằng chứng | Mức | Đề xuất |
|---|---|---|---|---|
| C-01 | Sprint5 có `GET /categories/tree/{categoryId}` khớp biểu thức danh mục nhưng không có trong `spec-review.md` mục 1; `GET /categories/{categoryId}` chỉ có ở with-bugs chưa ghi "không có đối chiếu" như CK-FZ-01 đòi | Đặc tả sprint5 đã tải; `spec-review.md` mục 1 dòng categories | Nhỏ | Ghi cả hai operation chỉ có ở một bản, kèm "không có đối chiếu" và lý do ngoài phạm vi sprint5 |
| C-02 | Số operation sprint5: `intake.md` mục 2 ghi 81, `spec-review.md` ghi 88 | Đếm lại trên đặc tả đã tải: 88 (kể cả `QUERY`) | Nhỏ | Sửa `intake.md` (bảng Lịch sử thay đổi) hoặc ghi cách đếm |
| C-03 | Khám phá dùng khoảng 170 request `GET`, ngân sách ở `intake.md` mục 6 là khoảng 60; không ghi là lệch | `spec-review.md` dòng "Khám phá"; `intake.md` mục 6 | Nhỏ | Ghi lệch và lý do ở `spec-review.md` hay `docs/ai-log.md`; đích loopback, chỉ đọc nên không có tác hại |

## D. Sai kỹ thuật / sai chuẩn

| # | Vấn đề | Bằng chứng | Mức | Đề xuất |
|---|---|---|---|---|
| D-01 | Oracle PR-6 có nguy cơ lấy từ hành vi. Đề xuất Q12 và định nghĩa "từ" trùng đúng hành vi đã đo của sprint5: loại từ nối `with` (sprint5 `q=with` trả 0 dù có tên chứa "with"), ranh giới từ ở dấu `-`, `.`, `(` (sprint5 `head` khớp `Cross-head`, `5m` khớp `7.5m`, `set` khớp `(Set)`). Ngưỡng "ít nhất 3 ký tự" không có nguồn: cả hai bản nhận từ khoá 2 ký tự (`q=sa` trả 5 và 7 sản phẩm). Quy tắc tách từ chỉ ở `fuzz-plan.md`, không nằm trong câu hỏi nên người duyệt không chốt nó | `q-and-a.md` Q12 cột "Đề xuất"; `fuzz-plan.md` mục 3 dòng PR-6; `spec-review.md` O-03, O-04; request kiểm ở mục "Phạm vi và cách kiểm" | Lớn | Viết lại Q12 theo nghiệp vụ (vì sao đầu từ, vì sao loại từ nối, ranh giới từ là gì), ghi rõ những điểm nào trùng hành vi sprint5 để người duyệt quyết có chủ ý; đưa quy tắc tách từ và độ dài tối thiểu vào câu hỏi; bỏ ngưỡng 3 ký tự nếu không có lý do nghiệp vụ. Thêm `O-xx` cho hành vi tách từ đã đo |
| D-02 | Chạy thuộc tính danh mục trên sprint5 làm đối chiếu là hợp lý, nhưng chưa có luật khi thuộc tính đỏ ở sprint5. Nếu không có luật, cách xử lý tự nhiên là chỉnh oracle cho tới khi sprint5 xanh, tức lấy oracle từ hành vi (FZ-10). Sprint5 cũng không sạch: O-07 trả 500 ở cả hai bản, O-05 trả 0 ở cả hai bản | `fuzz-plan.md` mục 3 gạch đầu dòng thứ hai; `spec-review.md` O-05, O-07 | Lớn | Ghi ở `fuzz-plan.md`: thuộc tính đỏ trên sprint5 thì dừng, mở câu hỏi mới cho người duyệt (oracle sai hay sprint5 có lỗi), không sửa oracle trước câu trả lời; kết quả sprint5 không đổi kết quả with-bugs. Ghi thêm giới hạn của đối chiếu: sprint5 chỉ 2 hãng nên đối chiếu PR-2, PR-7b theo hãng yếu |
| D-03 | Định nghĩa "từ là chuỗi chữ số liền nhau" đọc theo nghĩa đen là chuỗi chỉ gồm chữ số (0 → 9); người viết code bước 3 có thể cài sai và làm PR-6 vô nghĩa | `fuzz-plan.md` mục 3 dòng PR-6 | Nhỏ | Viết "chuỗi liền nhau gồm chữ cái và chữ số (mọi ký tự khác là ranh giới)", sau khi Q12 chốt (D-01) |
| D-04 | Đề xuất Q8 ("hành vi API hợp lý về nghiệp vụ là nguồn đúng") và Q7 lấy hành vi quan sát làm nguồn đúng thay vì requirement | `q-and-a.md` Q7, Q8 cột "Đề xuất" | Nhỏ | Đổi thành: bên đúng xác định theo AC hay câu trả lời của người duyệt; khi requirement im lặng thì ghi `spec-drift` kèm câu hỏi, không coi hành vi là chuẩn |
| D-05 | PR-7 cần đọc thuộc tính sản phẩm khác kiểu giữa hai bản: with-bugs `is_rental` là `0` / `1` và có `brand_id`, `category_id`; sprint5 `is_rental` là `true` / `false` và chỉ có `brand`, `category` lồng. So sánh theo một kiểu sẽ đỏ vì testware | `GET /products` trang 1 trên 8091 và 8092 | Nhỏ | Ghi ở `fuzz-plan.md` mục 3: oracle chuẩn hoá `is_rental` về bool, đọc `brand.id`, `category.id` lồng ở cả hai bản |
| D-06 | `sut/sources.json` ghi ảnh API và Schemathesis chỉ bằng digest, không có tag số bản (số bản 4.36.5 chỉ ở `intake.md`; nginx, MariaDB ghi ở chú thích compose) | `sut/sources.json` mục `images`; CK-FZ-19 đòi tag số bản và digest | Nhỏ | Ghi dạng `repo:tag@sha256:…` hay thêm trường phiên bản cho từng ảnh |

| D-07 | PR-1 sinh `a` 0–200, độ rộng 0–100 trong khi giá nằm trong 4,92–125,23 (with-bugs) và 3,55–178,2 (sprint5); nếu "chặn dữ liệu rỗng" cài bằng `assume` hay lọc, Hypothesis có thể báo health check `filter_too_much`, ra lỗi thay vì kết quả | `fuzz-plan.md` mục 3 dòng PR-1; giá đo từ mọi trang `GET /products` | Nghi ngờ | Ở bước 3 sinh khoảng giá từ giá thật trong danh mục vừa seed, hay đếm số ví dụ bị loại; kiểm khi chạy nháp |
| D-08 | Tập kỳ vọng của PR-6 và miền loại lá của PR-7b lấy từ chính bản đang test (`GET /products`, `/categories/tree` của with-bugs). Nếu các operation đó có lỗi cài sẵn, oracle sai theo | `fuzz-plan.md` mục 3 PR-6, PR-7b; O-08 cho thấy danh sách mặc định with-bugs đủ `total` ở lần khám phá | Nghi ngờ | Ghi phụ thuộc này ở `fuzz-plan.md`; test kiểm tập kỳ vọng có đúng `total` trước khi so, sai thì báo lỗi testware chứ không đỏ thuộc tính |

## E. Đề xuất quy trình

| # | Vấn đề | Bằng chứng | Mức | Đề xuất |
|---|---|---|---|---|
| E-01 | HITL #1 ủy quyền cho chính orchestrator đã viết đề xuất; với Q12 (đề xuất trùng hành vi sprint5) và câu hỏi mới ở A-01, B-01, người trả lời dễ chấp nhận đề xuất nguyên văn | `q-and-a.md` bảng "Cổng ủy quyền" | Nhỏ | Mỗi câu trả lời ghi lý do nghiệp vụ không dựa vào `O-xx`; Q12 và câu hỏi của A-01 đánh dấu để chủ đồ án xác nhận ưu tiên |

## Việc cần làm trước khi sang bước sau (xếp theo mức độ)

1. Lớn: A-01 (câu hỏi tìm kiếm với sản phẩm cho thuê), B-01 (câu hỏi quyền ghi danh mục), B-02 (PR-6 đọc mọi trang, Q14), B-03 (nguồn cho mệnh đề trang đủ của PR-3), D-01 (viết lại Q12, đưa quy tắc tách từ vào câu hỏi), D-02 (luật khi đỏ trên sprint5).
2. Nhỏ: B-04, B-05, C-01, C-02, C-03, D-03, D-04, D-05, D-06, E-01.
3. Nghi ngờ: D-07, D-08 kiểm ở bước 3 khi chạy nháp.

## Xử lý sau review

| # | Xử lý | Ghi chú |
|---|---|---|
| A-01 | Sửa | O-12 ở `spec-review.md`; Q16 blocking (tìm kiếm gồm sản phẩm cho thuê); tập kỳ vọng PR-6 gồm sản phẩm cho thuê |
| B-01 | Sửa | Q17 (ghi danh mục đòi token; đặc tả thiếu `security` là `spec-drift`); giới hạn ở `fuzz-plan.md` mục 6 |
| B-02 | Sửa | PR-6 đọc mọi trang của kết quả (`catalog.all_pages`); Q14 nêu PR-6 ở cột ảnh hưởng; `fuzz-plan.md` mục 3 |
| B-03 | Sửa | PR-3 đổi mệnh đề trang đủ thành `last_page` = ⌈`total` / `per_page`⌉, nguồn ở câu trả lời Q14 |
| D-01 | Sửa | Q12 viết lại theo nghiệp vụ, gồm định nghĩa "từ", ngưỡng 3 ký tự và từ nối cho chiều "phải tìm thấy"; ghi rõ điểm trùng hành vi sprint5; O-13 ghi hành vi tách từ |
| D-02 | Sửa | Luật "đỏ trên sprint5 thì mở câu hỏi, không sửa oracle" và hai giới hạn ở `fuzz-plan.md` mục 3 |
| B-04 | Sửa | `viewpoint.csv` VP-03 thêm Q13, VP-05 thêm Q11, VP-04 thêm Q16 |
| B-05 | Sửa | Ô "—" có lý do; gạch đầu dòng sprint5 thành bảng phủ rút gọn |
| C-01 | Sửa | `GET /categories/tree/{categoryId}` thêm ở `spec-review.md` mục 1, kèm câu "không có đối chiếu" |
| C-02 | Sửa | `intake.md` ghi 88 operation (Schemathesis đếm, gồm `QUERY`) |
| C-03 | Sửa | `intake.md` mục 6 ghi số request thực tế và lý do |
| D-03 | Sửa | "chuỗi liền nhau gồm chữ cái và chữ số" ở Q12 và `fuzz-plan.md` |
| D-04 | Sửa | Q7, Q8 viết lại: bên đúng theo AC và câu trả lời; requirement im lặng thì `spec-drift` kèm câu hỏi |
| D-05 | Sửa | Hàm chuẩn hoá chung `catalog.py` (`rental`, `brand_id`, `category_id`), ghi ở `fuzz-plan.md` mục 3 |
| D-06 | Giữ | Khuôn `sut/sources.json` của code mẫu chỉ có digest (máy kiểm đọc trường này); tag số bản ghi ở `docker-compose.yml`, `intake.md` mục 3 và `setup-env` |
| E-01 | Sửa | Mỗi câu trả lời có lý do nghiệp vụ; Q12, Q16 ghi "cần chủ đồ án xác nhận ưu tiên" ở nhãn Tổng hợp |
| D-07 | Kiểm ở bước 3 | Lần chạy thử trực tiếp PR-1 trên hai bản (30 ví dụ) không có health check `filter_too_much`; kiểm lại ở lần nháp |
| D-08 | Sửa | Fixture PR-6 kiểm danh sách đọc được đúng `total` trước khi so; ghi ở `fuzz-plan.md` mục 3 |
