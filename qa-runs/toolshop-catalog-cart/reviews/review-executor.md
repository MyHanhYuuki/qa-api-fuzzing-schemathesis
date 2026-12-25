# Review: executor, toolshop-catalog-cart

Biên bản review bước 4 (lần chạy chính thức, triage, so hai bản) của feature toolshop-catalog-cart.

- **Ngày · Reviewer**: 2026-12-25 · qa-reviewer
- **Phiên bản soát**: `a116956` cộng cây làm việc (`triage.md`, `test-cases.csv`, `test_nc.py` đã sửa; `run-results/`, `diff-versions.md`, `schemathesis-report/` chưa commit)
- **Kết luận**: Cần sửa
- **Số phát hiện**: Nghiêm trọng 0, Lớn 2, Nhỏ 3, Nghi ngờ 0
- **Phạm vi · Nguồn đối chiếu**: hồ sơ `run-20261225T035506Z.json`, `schemathesis-report/toolshop-catalog-cart/` (JSON, JUnit, cassette), `triage.md`, `diff-versions.md`, `q-and-a.md`, `reviews/pm/20261225-kickoff.md`, `fuzz/scope.json`

Lý do kết luận: số liệu của triage khớp hồ sơ và báo cáo công bố, loại của từng chữ ký có bằng chứng; nhưng hồ sơ lần chính thức chứa đường dẫn máy kèm tên người dùng, và code đã đổi sau lần chính thức nên lần chạy không còn là lần của code hiện tại (hai mục Lớn).

## Phạm vi và cách kiểm (đã chạy / mở / đo những gì)

- So tập chữ ký: `failures[].operations` của `report.json` công bố với `fuzz.<bản>.signatures` cộng `survey.findings` của hồ sơ: with-bugs 42 = 42 (41 trong phạm vi + `ST202 POST /products` khảo sát), sprint5 38 = 38, hiệu hai tập rỗng. Đếm theo mã của with-bugs: ST101 7, ST103 7, ST108 7 operation, ST201 7, ST202 8, ST203 2, ST204 2, ST401 2.
- So số ca và operation: with-bugs 1 241 ca, 20 / 20 operation; sprint5 1 425 ca, 25 / 25; `RUN_ID` của cả hai thư mục công bố là `run-20261225T035506Z`; `command` của báo cáo khớp `command` của hồ sơ và `fuzz/scope.json` (seed 42, `-n` 50, bốn pha, `--checks all`, không `--baseline`).
- `check_fuzz.py` trên thư mục `st` của lần nháp `run-20261225T034205Z` và của lần chính thức (hai bản): không có dòng lỗi; `check_fuzz.py` không tham số: 0 lỗi, 0 cảnh báo.
- Đọc toàn bộ thông báo lỗi của `junit.xml` with-bugs (dòng `curl`, mã trạng thái, thân phản hồi) cho từng dòng triage; đối chiếu câu trả lời Q5 → Q8, Q15 của `q-and-a.md` và AC-1, AC-5 của `requirement.md`.
- So cột "Bản" của triage với `diff-versions.md` và chữ ký sprint5 trong hồ sơ.
- Tìm đường dẫn máy, tên người dùng và token trong hồ sơ, `report.json`, `junit.xml`, `vcr-failures.yaml` công bố; tính `code_hash` của cây hiện tại bằng `scripts/lib/record.py`.
- Gọi lại bằng `curl` chỉ đọc lệnh của BUG-05 (`GET /brands/search?q=…%40`) lên hai bản.

## Checklist (mục 5: mã CK, Đạt / Không đạt + bằng chứng)

| Mã | Kết quả | Bằng chứng |
|---|---|---|
| CK-FZ-10 | Đạt | `check_fuzz.py` 0 lỗi trên lần nháp và lần chính thức; `command` khớp `fuzz/scope.json`; 20 operation chọn của with-bugs bằng danh sách `operations` của scope, 25 của sprint5 bằng 19 chung cộng 6 giỏ hàng; seed 42, `-n` 50, bốn pha; không `--baseline` |
| CK-FZ-16 | Đạt (tại thời điểm chạy) | Hồ sơ `mode` official, `valid` true, commit `a116956`, digest hai ảnh và ảnh Schemathesis ghi đủ, `seeded_at` trước mỗi bản, báo cáo mới (`RUN_ID` khớp); một lần chính thức; kết cục `failed` đọc từ hồ sơ (ba thuộc tính đỏ), không từ `st_exit`. Hiệu lực của lần chạy với code hiện tại: xem D-02 |
| CK-FZ-17 | Không đạt | Đủ cột; loại đúng dấu hiệu (A, D dưới đây); mọi `spec-drift` trỏ Q6, Q7, Q8 có câu trả lời ủng hộ; mọi `noise` có dòng ở mục 4; mọi `duplicate` trỏ chữ ký đại diện có dòng `real-bug`. Cột "Bản" có hai dòng không lấy từ `diff_versions.py` và một dòng sai (C-01); dòng `ST108 POST /brands` mô tả sai request (C-02) |
| CK-FZ-18 | Đạt | `reviews/pm/20261225-kickoff.md` nằm trong commit `a116956`, chính commit của lần chính thức nên có trước lần chạy; đã soát từng quyết định ủy quyền của bốn cổng; điều kiện PM-20261225-2 (Q12, Q16 chưa xác nhận) xử lý bằng chấp nhận rủi ro ở `docs/ai-log.md` #5 |

## A. Phát hiện mới (đã kiểm chứng trên sản phẩm thật)

Không có phát hiện mới ở phần triage. Phân loại kiểm theo bằng chứng JUnit:

- `real-bug`: ST101 của năm operation và chuỗi stateful có `[500]` kèm `curl` đúng như cột lý do; `ST201 PUT /brands/{brandId}` (ca OcNkjp) `PUT` không thân trả `200 {"success":true}`, trái AC-1 "request sai đặc tả bị từ chối bằng 4xx"; `ST203 DELETE /brands/{brandId}` (i6pYJv) `DELETE` không header trả 409 thay vì 401, trái AC-5.
- `spec-drift`: `ST108 POST /categories` thân 409 khớp nhiều nhánh `oneOf` (Q6); `ST108 GET /products`, `/products/search` lệch kiểu trường phân trang (Q7); ba `ST201 GET …/search` thiếu `q` vẫn 200, bốn `ST202` của `POST`, `PUT` bị 422 vì dữ liệu API đòi mà đặc tả không khai (Q8).
- `noise`: `ST204` (TRACE 405 không `Allow`, Q5), `ST201 GET /products` (`by_category=null&by_category=null` được nhận, Q15 chấp nhận bỏ qua), ba `ST202 DELETE` (422 cho id đã xoá hay vượt cỡ); cả năm có quyết định ở mục 4.

## B. Thiếu sót

| # | Vấn đề | Bằng chứng | Mức | Đề xuất |
|---|---|---|---|---|
| B-01 | Có lần nháp `run-20261225T041210Z` sau lần chính thức (thư mục `test-results/fuzz-draft/`, chưa có hồ sơ JSON) mà mục 1 của triage không ghi | Thư mục tạo lúc 04:12Z, sau lần chính thức 03:55Z | Nhỏ | Ghi vào mục 1 (mục đích, kết cục) khi lần nháp xong, hay xoá nếu bỏ dở; lần nháp không thay lần chính thức |

## C. Không nhất quán giữa các file

| # | Vấn đề | Bằng chứng | Mức | Đề xuất |
|---|---|---|---|---|
| C-01 | Cột "Bản" của triage ghi theo `diff_versions.py`, nhưng `ST101 Stateful tests` và `ST204 *` không có dòng nào ở `diff-versions.md` (không phải operation chung) mà vẫn ghi "with-bugs". `ST204` sai: hồ sơ sprint5 cũng có `ST204 TRACE /categories/tree`. `ST101 Stateful tests` ghi "with-bugs" nhưng lệnh `curl` của ca (BUG-05) gọi lại trên sprint5 cũng trả 500. Ngoài ra triage dùng lẫn "with-bugs" và "chỉ with-bugs" | `diff-versions.md` (không có hai chữ ký này); hồ sơ `fuzz.sprint5.signatures`; `curl` 2026-12-25: 8091 → 500, 8092 → 500 | Nhỏ | Hai dòng này ghi "không so được" (hay "—") kèm ghi chú "ngoài `diff_versions.py`"; nếu muốn so tay thì ghi rõ là so tay; dùng một cách gọi theo `diff-versions.md` |
| C-02 | Dòng `ST108 POST /brands` viết "API nhận `name` là số (`0`)", nhưng request của ca trong JUnit gửi chuỗi `"name": "0"`; phản hồi 201 mới là `{"name":0,"slug":0,...}`. Cùng dòng gộp hai ca khác loại (ca 201 `real-bug`, ca 409 `spec-drift` Q6) và cột "Bản" "cả hai" đến từ ca 409, trong khi bug chỉ có ở with-bugs (`defects.md` ghi "chỉ with-bugs") | `junit.xml` with-bugs, ca 3lQlCK: `-d '{"name": "0", "slug": "0000…"}'` → `[201] {"name":0,"slug":0,"id":22}`; ca o8UcDs 409 | Nhỏ | Sửa lý do thành "tên chuỗi `"0"` được lưu và trả kiểu số"; ghi rõ cột "Bản" thuộc chữ ký (gồm ca 409), không thuộc bug |

## D. Sai kỹ thuật / sai chuẩn

| # | Vấn đề | Bằng chứng | Mức | Đề xuất |
|---|---|---|---|---|
| D-01 | Hồ sơ lần chính thức chứa đường dẫn tuyệt đối của máy chạy, gồm tên người dùng: khối "Explanation:" của Hypothesis lọt vào ví dụ thu nhỏ của NC-3. Hồ sơ nằm ở `run-results/`, sắp commit lên repo công khai. `test_nc.py` đã sửa để cắt khối này, nhưng hồ sơ cũ vẫn mang nó | Hồ sơ, `tests[15].properties.negative_control[0].shrunk` (test `test_nc3_reversed_sort_oracle`); `report.json`, `junit.xml`, cassette công bố không có đường dẫn máy, `Authorization` là `[Filtered]`, không chuỗi `eyJ…` | Lớn | Không commit hồ sơ này; sau khi commit bản sửa `test_nc.py`, chạy một lần chính thức mới trên cây sạch (xem D-02) và tìm lại đường dẫn máy trong hồ sơ mới trước khi commit |
| D-02 | Code đổi sau lần chính thức: `test_nc.py` (trong `CODE_PATHS`) sửa sau khi ghi hồ sơ, `code_hash` hiện tại `7c7c8d8a…` khác `ea880f2c…` của hồ sơ. Theo C-05 kết quả của lần chạy hết hiệu lực với code hiện tại; `build_rtm.py` chạy lại sẽ ghi "Hết hiệu lực", còn `rtm.md`, `triage.md`, báo cáo đang dựa vào lần chạy cũ | `git diff` `tests/negative-controls/toolshop-catalog-cart/test_nc.py`; `record.code_hash('.')` | Lớn | Commit bản sửa, seed lại, chạy lần chính thức mới; cập nhật mục 1 và dòng "Lần chạy gần nhất" của triage, sinh lại `diff-versions.md`, `rtm.md`; id ca của `defects.md` lấy theo lần mới. Đổi chỉ ở phần cắt văn bản của NC nên tập chữ ký dự kiến không đổi; lệch thì triage lại chữ ký mới |

## E. Đề xuất quy trình

| # | Vấn đề | Bằng chứng | Mức | Đề xuất |
|---|---|---|---|---|
| E-01 | Cột "Id ca" của triage là id của lần nháp (đổi mỗi lần chạy), `defects.md` dùng id của lần chính thức: người đọc triage không tra được ca trong báo cáo công bố | `triage.md` mục 2 (8Pmyzq) và `junit.xml` công bố (8X7eHT) | Nhỏ | Không tính vào số phát hiện. Sau lần chính thức, thêm id của lần chính thức vào cột hay ghi chú dòng; `check_docs.py` hay máy kiểm của topic có thể so cột với hồ sơ |

## Việc cần làm trước khi sang bước sau (xếp theo mức độ)

1. Lớn (D-01, D-02): giữ hồ sơ cũ ngoài commit; commit bản sửa `test_nc.py`, chạy lần chính thức mới, soát lại đường dẫn máy, cập nhật triage, `diff-versions.md`, `rtm.md`, id ca của bug.
2. Nhỏ (C-01, C-02, B-01): sửa cột "Bản" của hai dòng ngoài `diff_versions.py`, lý do dòng `ST108 POST /brands`, ghi lần nháp sau lần chính thức.

## Xử lý sau review

| # | Xử lý | Ghi chú |
|---|---|---|
| D-01 | Sửa | `falsifying()` cắt khối `Explanation:` (commit `be2c3d0`); hồ sơ `run-20261225T035506Z` rút lại, không commit |
| D-02 | Sửa | Lần chính thức mới `run-20261225T043259Z` trên `be2c3d0`: cùng 41 + 38 chữ ký, cùng ba PR đỏ, NC 4/4; triage, `diff-versions.md`, RTM, id ca và `repro.py` làm lại theo lần mới |
| C-01 | Sửa | `ST204 *` và `ST101 Stateful tests` ghi "cả hai"; ghi chú cách lấy cột "Bản" cho chữ ký không phải operation chung |
| C-02 | Sửa | Lý do dòng `ST108 POST /brands` theo request thật (chuỗi `"0"`), tách ca 201 (BUG-06) và ca 409 (Q6), giải thích "cả hai" là của chữ ký |
| B-01 | Sửa | Mục 1 của triage ghi nháp `run-20261225T041210Z` và lần chính thức rút lại |
