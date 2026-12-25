# Test Completion Report (Báo cáo hoàn tất kiểm thử)

Báo cáo hoàn tất đợt fuzz API Toolshop, feature `toolshop-catalog-cart`.

- **Prepared by**: orchestrator, 2026-12-25; **Reviewed by**: qa-reviewer, project-manager; **Approved by**: chủ đồ án (chưa duyệt)
- **Scope (Phạm vi)**: Toolshop 2.5, hai bản, 1 feature
- **Results (Kết quả)**: 13 TC · Passed 10 · known-bug fail 3 · 0 unexpected / 0 flaky
- **Defects (Bug)**: 11 Deferred (1 Critical, 2 High; mục 4)
- **Source (Nguồn số liệu)**: `run-20261225T043259Z` (commit `be2c3d0`), RTM, `defects.md`

## Môi trường

Biên bản soát: `qa-runs/toolshop-catalog-cart/reviews/review-final.md`, `reviews/pm/20261225-closing.md`.

| Thành phần | Giá trị |
|---|---|
| API with-bugs | `testsmith/practice-software-testing-sprint5-with-bugs-api@sha256:20f0de5742ad0f27bf414058b040ee56d4c85016858fef01b53c2de88adf55dd` |
| API sprint5 | `testsmith/practice-software-testing-sprint5-api@sha256:881cb7ecd76477994728648c0c16f6e9d2beed0f0217734843a32a7bb92553f0` |
| Web, CSDL | nginx `1.30.9-alpine`, MariaDB `10.6.11` (digest ở `docker-compose.yml`) |
| Schemathesis | 4.36.5, `schemathesis/schemathesis@sha256:99257264f68626e01d55a07478fc8a58f4f6a4a09d1899c1ddc5a98fb3239ba4` (Hypothesis 6.177.1 trong ảnh) |
| Venv | Python 3.12, Hypothesis 6.178.0, pytest 9.2.0, httpx 0.29.0 (`requirements.lock` có hash) |
| Đặc tả | with-bugs SHA-256 `4f3e8d5b1d78c1a5bba104c45964afea9e2a40af7f89daf5dd3e6f596dd3f603`; sprint5 `a1b79c7e0df4ee64f3ae0fbc76401c1e2071fc5fbaa00bb8b89d482df09e9580`; commit `9e7736c3`, khớp `GET /docs` của bản đang chạy |
| Cấu hình fuzz | seed 42, `-n` 50, bốn pha, `--checks all`, `--workers 1`; profile Hypothesis `official` (30 ví dụ, `derandomize`, không database) |

## Tóm tắt và khuyến nghị (Summary and recommendation)

- Bộ test chạy đúng và đo được: NC-1 → NC-4 đỏ đúng chỗ ở lần chính thức; mọi chữ ký của bản with-bugs có quyết định; thuộc tính danh mục xanh trên sprint5 nên oracle thoả được.
- Bản with-bugs không nên phát hành: BUG-08 (Critical, P1) cho xoá hãng và sản phẩm không cần đăng nhập; BUG-10 làm bộ lọc "không cho thuê" trả đúng phần ngược lại.
- Lần nháp sau lần chính thức (`run-20261225T044409Z`) khớp từng chữ ký và từng test (`compare_draft.py`: 31 test, 79 chữ ký), nên kết quả tái hiện được trên máy khác và trên CI.

## 1. Phạm vi (Scope)

- with-bugs, vai `triage`: 20 operation danh mục; `POST /products` chỉ khảo sát (không có ca được nhận vì id hãng, loại, ảnh do fuzz sinh không tồn tại).
- sprint5, vai `reference`: 19 operation danh mục chung, 6 operation giỏ hàng khảo sát.
- Thuộc tính: PR-1, PR-2, PR-3, PR-6, PR-7a, PR-7b (hai bản), PR-5 (sprint5); NC-1 → NC-4.
- Ngoài phạm vi: người dùng, hoá đơn, thanh toán, giao diện, route ngoài đặc tả, tải; thao tác ghi danh mục không token (Q17).

## 2. Môi trường (Environment)

- **Public reference build (Bản công khai để tham khảo)**: [testsmith-io/practice-software-testing](https://github.com/testsmith-io/practice-software-testing) release 2.5
- **Test environment (Môi trường chạy test)**: hai bản trên `127.0.0.1:8091`, `127.0.0.1:8092`, ảnh ghim digest (bảng "Môi trường" ở đầu); giấy phép không cho host lại và fuzz ghi, xoá dữ liệu nên chạy cục bộ.

## 3. Kết quả (Results)

| Phần | with-bugs | sprint5 |
|---|---|---|
| Thuộc tính | PR-1, PR-2, PR-3 xanh; PR-6, PR-7a, PR-7b đỏ (BUG-09 → BUG-11) | PR-1, PR-2, PR-3, PR-5, PR-6, PR-7a, PR-7b xanh |
| Fuzz | 20 / 20 operation, 1 241 ca, 41 chữ ký trong phạm vi triage + 1 khảo sát, 33,2 giây | 25 / 25 operation, 1 425 ca, 38 chữ ký, 42,8 giây |
| Đối chứng âm | NC-1 `{ST108 GET /products/{productId}}`, NC-2 `{ST101 GET /brands/{brandId}}`, NC-3 `brand=None, page=1`: đỏ đúng chỗ | NC-4 add → add cùng sản phẩm: đỏ đúng chỗ |

Kết cục lần chính thức: `failed` (hợp lệ) vì ba thuộc tính đỏ là bug đã duyệt; phần fuzz của cả hai bản `passed` (mọi chữ ký đã triage).

**Triage theo loại (41 chữ ký của with-bugs)**

| Loại | Số chữ ký | Ghi chú |
|---|---|---|
| `real-bug` | 8 | BUG-01 → BUG-08 (chữ ký đại diện) |
| `duplicate` | 17 | ST103 cùng ca 500 (7), ba bug gộp nhiều operation (BUG-04, BUG-06, BUG-07, BUG-08) |
| `spec-drift` | 10 | Q6 (1), Q7 (2), Q8 (7) |
| `noise` | 6 | `ST204 *` (2 chữ ký TRACE), `ST201 GET /products` (Q15), `ST202 DELETE` ×3 |

**So hai bản (bằng chứng phụ, 19 operation chung)**: chỉ sprint5 5, chỉ with-bugs 3 (ba `ST108` do hãng tên `"0"`, BUG-06), cả hai 14, không so được 24 (id ULID của sprint5 gần như chỉ nhận 404). BUG-01, BUG-02, BUG-03, BUG-05 có ở cả hai bản (BUG-03, BUG-05 kiểm thêm bằng `curl` trên sprint5 vì operation không so được hay không phải operation chung).

**Chữ ký đối chiếu và khảo sát (không triage)**

- sprint5 (vai `reference`) có 38 chữ ký: 30 trên operation chung (liệt kê ở `diff-versions.md`, cột "Ca nhận ở sprint5"), `ST108 Stateful tests`, `ST204` ở `TRACE /carts`, `/carts/{id}`, `/carts/{cartId}`, `/carts/{cartId}/product/quantity`, `/carts/{cartId}/product/{productId}`, `/brands/{brandId}`, `/categories/{categoryId}`; đáng chú ý: `ST101` (5xx trên bản sạch) ở `POST /brands`, `POST /categories`, `POST /products`, `PUT /products/{productId}`, `GET /categories/search`, `GET /products`, `GET /products/{productId}/related`. Danh sách đủ: hồ sơ lần chính thức, khoá `fuzz.sprint5.signatures`.
- Khảo sát giỏ hàng (sprint5): `POST /carts/{id}`, `PUT /carts/{cartId}/product/quantity`, `DELETE /carts/{cartId}/product/{productId}` không có ca được nhận (cảnh báo `missing_test_data`); không có chữ ký ngoài `ST204`. PR-5 phủ luồng giỏ bằng dữ liệu thật và xanh.
- Khảo sát with-bugs: `ST202 POST /products`.

## 4. Bug theo severity và priority (Defects by severity and priority)

| Severity | P1 | P2 | P3 | Tổng |
|---|---|---|---|---|
| Critical | 1 (BUG-08) | 0 | 0 | 1 |
| High | 0 | 2 (BUG-10, 11) | 0 | 2 |
| Medium | 0 | 5 (BUG-02, 03, 05, 06, 09) | 0 | 5 |
| Low | 0 | 0 | 3 (BUG-01, 04, 07) | 3 |

- Severity và priority chấm riêng theo C-16 và kế hoạch test mục 5.1: BUG-10, BUG-11 High nhưng P2 (lọc sai, có cách khác; P1 chỉ cho tiền, bảo mật, chặn luồng); BUG-01 hạ một bậc vì chỉ gặp khi sửa URL; BUG-03 nâng một bậc vì lộ stack trace; BUG-06 giữ Medium vì bản ghi đọc lại sai.
- Tất cả `Deferred`: hệ thống mẫu không có đội sửa.

## 5. Độ phủ (Coverage)

- **Requirements**: 8/8 AC có ít nhất một TC; AC đạt theo RTM: 6/8 (AC-7, AC-8 không đạt). RTM sinh bằng script ghi AC-1, AC-5 "Đạt" vì lần chạy triage `passed` khi chữ ký đã phân loại, và gắn bug theo TC nên AC-1, AC-5 cùng liệt kê BUG-01 → BUG-08; xét bug đang mở theo cột AC của `defects.md`, AC-1 (BUG-01 → BUG-07) và AC-5 (BUG-08, Critical) là không đạt: AC đạt thật 4/8. Giới hạn này của `build_rtm.py` ghi ở `docs/ai-log.md` #6; `rtm.md` không sửa tay.
- **Techniques**: fuzz theo đặc tả bốn pha (examples, coverage, fuzzing, stateful); kiểm thử dựa trên thuộc tính; state machine; đối chứng âm; khám phá chỉ đọc (O-01 → O-13) trước khi thiết kế.
- **Bảng phủ operation × loại kiểm**: `qa-runs/toolshop-catalog-cart/spec-review.md` mục 3; mọi operation của with-bugs có đủ năm loại check, ba `DELETE` có kiểm xác thực, thuộc tính phủ `GET /products`, `GET /products/search`.
- **Independent reproduction**: 11/11 bug tái hiện 2/2 trên bản vừa seed: 7 bằng `repro.py` (curl từ cassette), BUG-03, BUG-06, BUG-08 thêm bước thủ công, BUG-09 → BUG-11 bằng `curl` từ ví dụ thu nhỏ.

## 6. Sai lệch và rủi ro (Deviations and risks)

- **Cổng ủy quyền**: HITL #0 → #3 ủy quyền cho orchestrator (bảng "Cổng ủy quyền" của `q-and-a.md`); review khởi động `reviews/pm/20261225-kickoff.md`. Chủ đồ án xác nhận cả bốn cổng 2026-12-25, đúng như các quyết định đã ghi: câu trả lời Q3, Q4, Q10, Q12, Q16 giữ nguyên, kế hoạch test bản 1.1, 11 bug cùng severity và priority. Rủi ro đảo oracle sau lần chính thức (`docs/ai-log.md` #5) đã đóng: không cần HITL #1 bổ sung hay lần chính thức mới.
- **Giới hạn đã biết**: giỏ hàng chỉ thử trên sprint5; operation id ULID của sprint5 chỉ nhận 404 với dữ liệu sinh tự động; `POST /products` của with-bugs không có ca được nhận; tìm nhiều từ chưa có quy tắc; lọc theo loại cha ngoài phạm vi (Q11); ghi danh mục không token chưa đo (Q17).
- **Rủi ro tồn dư được chấp nhận**: chủ đồ án chấp nhận 2026-12-25 hai rủi ro còn lại: thao tác ghi danh mục không token chưa đo đủ (Q17) và giỏ hàng chỉ thử trên sprint5; cả hai chuyển đợt bảo mật hay đợt sau.
- **`spec-drift` còn mở**: đặc tả with-bugs thiếu `page` (Q14), khai thừa `q` bắt buộc, thiếu trường bắt buộc của `POST`, kiểu `to` sai, `oneOf` mơ hồ ở 409 (Q6 → Q8); chờ chủ hệ thống sửa đặc tả.
- **Lần chính thức rút lại**: `run-20261225T035506Z` (commit `a116956`) có cùng kết quả nhưng hồ sơ mang đường dẫn tuyệt đối của máy chạy (khối "Explanation:" của Hypothesis ở ví dụ thu nhỏ NC-3); sửa testware (commit `be2c3d0`) rồi chạy lần chính thức mới, hồ sơ cũ không công bố, không vào RTM (`triage.md` mục 1, 5).
- **Thay đổi so với kế hoạch**: thuộc tính danh mục chạy thêm trên sprint5 làm đối chiếu (quyết định ở HITL #2, `intake.md` mục 5); ví dụ priority ở kế hoạch mục 5.1 sửa sau HITL #3 (v1.1) vì ví dụ P1 cũ trái tiêu chí P1 của C-16: theo v1.0, BUG-09 → BUG-11 là P1; chủ đồ án duyệt bản 1.1 ngày 2026-12-25, ba bug giữ P2.
- **Luật lượt 2**: bốn bước có phát hiện Lớn (test-design, test-impl, executor, defects) chỉ có bảng "Xử lý sau review", không có mục "Kiểm lại lượt 2" riêng; review cuối kiểm lại các điểm Lớn thay cho lượt 2.
- **Cassette công bố**: trang lỗi debug HTML (1 ở with-bugs, 4 ở sprint5) có mã nguồn của Toolshop, đã gỡ bằng `tools/strip_debug_pages.py` (review cuối A-01); cassette còn dữ liệu mẫu do API trả về (tên sản phẩm, hãng); chủ đồ án quyết giữ trong cassette công bố, 2026-12-25 (review cuối N-01).
- **Sửa file "không chỉnh" của kit**: một test đơn vị đổi đường dẫn sau khi gỡ bộ mẫu (`docs/ai-log.md` #2).
- **CI**: workflow chưa chạy trên runner cho đồ án này; lần push đầu do chủ đồ án theo dõi.

### Tiêu chí kết thúc (Exit criteria)

| Tiêu chí | Trạng thái | Ghi chú |
|---|---|---|
| Nhóm 1: tài liệu, review mọi bước, máy kiểm 0 lỗi | Đạt | `check_docs.py`, `check_fuzz.py` 0 lỗi; review bước 0a → 8 có biên bản |
| Nhóm 1: lần chính thức đúng cấu hình, mọi chữ ký triage có dòng, PR và NC chạy | Đạt | `run-20261225T043259Z` |
| Nhóm 1: bug tái hiện ≥ 2 lần, RTM sinh bằng script | Đạt | 11/11; giới hạn RTM ở mục 5 |
| Nhóm 1: cổng ủy quyền có ngày xác nhận của chủ đồ án | Đạt | bốn cổng xác nhận 2026-12-25 (bảng "Cổng ủy quyền" của `q-and-a.md`) |
| Nhóm 1: `spec-drift` có câu trả lời hay ghi mở | Đạt | ghi mở ở mục 6 |
| Nhóm 2: không còn bug Critical / High mở | Không đạt | BUG-08 Critical, BUG-10, BUG-11 High, `Deferred` không có quyết định chấp nhận rủi ro |

- Trạng thái: nhóm 1 đạt (bốn cổng xác nhận 2026-12-25); nhóm 2 không đạt (hệ thống mẫu không phát hành).

### Rủi ro và bug còn mở (Unresolved risks and open defects)

- 11 bug `Deferred`, gồm BUG-08 Critical (xoá không token).
- Câu trả lời oracle Q3, Q4, Q10, Q12, Q16: chủ đồ án xác nhận 2026-12-25, không còn mở.
- Chưa đo: ghi danh mục không token (Q17); giỏ hàng chỉ trên sprint5; CI chưa chạy trên runner. Q17 và giỏ hàng là rủi ro tồn dư chủ đồ án đã chấp nhận 2026-12-25.

## 7. Bài học (Lessons learned)

- Câu hỏi về quy tắc nhiều chiều (tìm kiếm) phải tách chiều "chỉ trả đúng" và "không bỏ sót" trước khi trả lời; chạy thuộc tính trên bản đối chiếu giúp thấy câu hỏi còn thiếu (`docs/ai-log.md` #3).
- Kết cục lần chạy không tách được "bug đã duyệt" với "phát hiện mới" khi bug tìm bằng thuộc tính; dựa vào `compare_draft.py` để CI xanh.
- Chữ ký `ST203` (409 khi không token) chỉ cho thấy request đi qua lớp xác thực; xoá một bản ghi không bị dùng mới chứng minh mức Critical.

## 8. Khuyến nghị (Recommendation)

- **System under test**: không phát hành bản with-bugs; sửa BUG-08 trước (P1), rồi BUG-10, BUG-09, BUG-11 và các 5xx (P2); tắt chế độ debug (BUG-03, cả hai bản).
- **Test suite**: giữ PR-6, PR-7a, PR-7b và chữ ký đã triage làm hồi quy (CI so nháp với lần chính thức); khi bug được sửa, lần chính thức mới phải mất chữ ký hay làm thuộc tính xanh.
- **Đợt sau**: các hạng mục ở mục 9.

## 9. Cải tiến trong tương lai (Future improvements)

- Cấp id thật cho operation có id của sprint5 (hook hay dữ liệu mẫu) để bản đối chiếu có ca được nhận.
- Thuộc tính cho ghi danh mục không token (Q17) và cho tổng tiền giỏ có giảm giá.
- Quy tắc tìm nhiều từ; lọc theo loại cha (Q11).
- NC riêng cho PR-6, PR-7 (oracle đảo) để chứng minh độc lập với bug của with-bugs.

## 10. Ứng viên bug ngoài phạm vi (Out-of-scope defect candidates)

| Quan sát | Vì sao ngoài phạm vi | Đợt / topic nên nhận |
|---|---|---|
| O-11: with-bugs mở route ngoài đặc tả `GET /logs/laravel.log` (biết từ lần thăm dò của topic) | Không thuộc 20 operation đã duyệt; không gửi request ở đợt này | Đợt bảo mật, topic `security-web-api` |
| Trang lỗi debug có stack trace ở mọi 500 dạng HTML (thấy qua BUG-03) | Kiểm cấu hình máy chủ không thuộc fuzz theo đặc tả | Đợt bảo mật |
| sprint5 trả 5xx ở `POST /brands`, `POST /categories`, `POST /products`, `PUT /products/{productId}` (chữ ký `reference`) | Bản đối chiếu không triage | Đợt sau nếu sprint5 thành bản được test |

## Phụ lục cho đội AI agent

- Cách soát: intake và script-gen tự soát trong phiên; bước 1, bước 2 + kế hoạch + review khởi động PM, bước 4 + 6 + 7, review cuối do agent con độc lập (`docs/ai-log.md` #4).
- Sai sót đã bắt: oracle tìm kiếm suýt lấy từ hành vi (review bước 1, D-01); TC-011 hẹp hơn câu trả lời (review bước 2, A-01).

## Notes (Ghi chú)

- Báo cáo Schemathesis công bố ở `schemathesis-report/toolshop-catalog-cart/` là của lần chính thức, đã che token; không có HAR, ndjson.
- Bộ gỡ bằng `python scripts/stack.py down` (container, volume, mạng) sau review cuối; ảnh giữ lại.

## Change history (Lịch sử thay đổi)

| Ngày | Phiên bản | Thay đổi | Lý do |
|---|---|---|---|
| 2026-12-25 | 1.0 | Bản đầu | Kết thúc đợt |
| 2026-12-25 | 1.1 | Ghi xác nhận của chủ đồ án: bốn cổng ủy quyền, kế hoạch 1.1, 11 bug, dữ liệu mẫu trong cassette, rủi ro tồn dư; tiêu chí nhóm 1 về cổng ủy quyền thành Đạt | Chủ đồ án xác nhận 2026-12-25 |
