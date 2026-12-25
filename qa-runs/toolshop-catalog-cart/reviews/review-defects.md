# Review: defects, toolshop-catalog-cart

Biên bản review bước 6 (bug report) và bước 7 (RTM) của feature toolshop-catalog-cart.

- **Ngày · Reviewer**: 2026-12-25 · qa-reviewer
- **Phiên bản soát**: `a116956` cộng cây làm việc (`defects.md`, `evidence/bugs/`, `rtm.md`, `docs/bao-cao-hoan-tat.md` chưa commit)
- **Kết luận**: Cần sửa
- **Số phát hiện**: Nghiêm trọng 0, Lớn 3, Nhỏ 4, Nghi ngờ 2
- **Phạm vi · Nguồn đối chiếu**: `defects.md`, `evidence/bugs/BUG-01` → `BUG-11`, `rtm.md`, `triage.md` mục 4, `docs/ke-hoach-kiem-thu.md` mục 5.1, `docs/qa-kit/rules-core.md` C-16, `docs/bao-cao-hoan-tat.md` mục 5, `schemathesis-report/toolshop-catalog-cart/`

Lý do kết luận: 11 bug có lệnh tái hiện 2/2, bằng chứng không có token và BUG-08 (Critical) tái hiện đúng; nhưng BUG-03 mô tả hẹp hơn lỗi thật và ghi sai bản, priority của ba bug lọc, tìm kiếm lệch bảng tiêu chí của kế hoạch test, và RTM gắn bug sai AC (ba mục Lớn).

## Phạm vi và cách kiểm (đã chạy / mở / đo những gì)

- Đọc 11 bug và 13 file bằng chứng; tìm chuỗi `eyJ…`, `Bearer ey`, `password` trong `evidence/`: không có; lệnh dùng `$TS_TOKEN`, cassette công bố ghi `Authorization: [Filtered]`.
- `curl` chỉ đọc lên 8091 và 8092: lệnh của BUG-01, BUG-02, BUG-03, BUG-05, BUG-09, BUG-10, BUG-11; thêm biến thể `GET /products/200/related`, `/products/1/related`, `/products/99999999/related`.
- BUG-08: `stack.py seed --version=with-bugs`, `DELETE /brands/3` không header → 204, `GET /brands/3` → 404; đối chiếu `DELETE /categories/12` không header → 401; seed lại, `GET /brands/3` → 200.
- So severity, priority của 11 bug với bảng C-16 và ví dụ của đồ án ở `docs/ke-hoach-kiem-thu.md` mục 5.1; đếm số bug khác cặp mặc định.
- So `rtm.md` với `defects.md` (cột AC), `test-cases.csv` và hồ sơ lần chính thức; đọc cách xử lý ở `docs/bao-cao-hoan-tat.md` mục 5.

## Checklist (mục 5: mã CK, Đạt / Không đạt + bằng chứng)

| Mã | Kết quả | Bằng chứng |
|---|---|---|
| CK-FZ-20 | Đạt | Mỗi bug có chữ ký hay thuộc tính, id ca của lần chính thức, bản; đầu file ghi digest, SHA-256 đặc tả, seed; `curl` nhắm `127.0.0.1`, token qua biến; tái hiện 2/2 (BUG-06 `repro.py` 1/2 vì chọn ca 409, đã giải thích và bù bằng `repro-manual.txt`); thuộc tính đỏ có ví dụ thu nhỏ; severity có lý do theo C-16, trừ BUG-06 (B-01) |
| CK-FZ-21 | Không đạt | `rtm.md` sinh bằng `build_rtm.py`, đọc đúng lần chính thức hợp lệ, `schemathesis-report/` chỉ của lần chính thức (`RUN_ID` khớp); nhưng code đã đổi sau lần chạy (`review-executor.md` D-02) nên RTM không còn ứng với code hiện tại, và bug gắn theo TC nên sai AC (D-02 dưới đây) |
| CK-DEF-01 | Đạt | Bước có URL, thân, id cụ thể; bug cần dữ liệu có điều kiện "bản vừa seed" |
| CK-DEF-02 | Đạt | Mong đợi trích Q9, Q10, Q12, Q15, AC-1, AC-5; thực tế khớp lần gọi lại của reviewer (BUG-09: `adju` trả 6, 5 tên không chứa từ khoá; BUG-10: 3 sản phẩm cho thuê; BUG-11: `total` 27, trang 3 có Excavator, Bulldozer, Crane) |
| CK-DEF-03 | Không đạt | Severity và priority có cột riêng, có quyết định HITL #3; nhưng 9/11 bug là cặp mặc định (Low-P3, Medium-P2, Critical-P1) và priority của BUG-09, BUG-10, BUG-11 trái ví dụ của kế hoạch test (D-01) |
| CK-DEF-04 | Không đạt | Tiêu đề đọc là hiểu nhưng không theo dạng `[Chức năng] hành vi sai` (C-01) |
| CK-DEF-05 | Đạt | Môi trường, tần suất 2/2, TC, AC, đường dẫn bằng chứng có ở bảng và chi tiết |
| CK-DEF-06 | Không đạt | BUG-08, BUG-06, BUG-09 có đối chiếu sprint5 hay biến thể; BUG-03 không thử id không tồn tại bình thường nên bỏ sót phạm vi thật (A-01) |
| CK-DEF-07 | Không đạt | Mọi AC có TC; số liệu khớp lần chính thức; nhưng AC-1, AC-5 "Đạt" khi có bug đang mở và bug gắn sai AC (D-02) |
| CK-DEF-08 | Không áp dụng | Topic này không đánh dấu test bug đã biết trong code; thuộc tính đỏ giữ nguyên làm hồi quy |

## A. Phát hiện mới (đã kiểm chứng trên sản phẩm thật)

| # | Vấn đề | Bằng chứng | Mức | Đề xuất |
|---|---|---|---|---|
| A-01 | BUG-03 không chỉ xảy ra với id vượt cỡ: mọi id sản phẩm không tồn tại ở `/related` trả 500 kèm trang lỗi debug, và lỗi có ở cả hai bản; `defects.md` ghi tiêu đề "id vượt cỡ" và bản "with-bugs" | 8091: `/products/200/related` → 500 (863 KB), `/products/1/related` → 200; 8092: `/products/2537205948779683905536/related` → 500 (890 KB), `/products/1/related` (id không tồn tại vì sprint5 dùng ULID) → 500; `junit.xml` sprint5 có ST101 ở `GET /products/0/related`; `GET /products/99999999` → 404 ở cả hai bản | Lớn | Sửa tiêu đề thành "id sản phẩm không tồn tại ở `/related` trả 500 và trang lỗi debug", bản "cả hai", thêm biến thể vào bằng chứng; xét lại severity (link cũ tới sản phẩm đã xoá cũng gặp, không chỉ khi sửa URL tay) và dòng khuyến nghị của báo cáo |
| A-02 | BUG-05 ghi bản "with-bugs" nhưng đúng lệnh `curl` của bug trả 500 cả ở sprint5 | `GET /brands/search?q=%C3%84%C3%B0%F1%B9%BA%9A%C3%8Dp%C3%93%C2%BE%C3%B7P%40`: 8091 → 500, 8092 → 500 | Nhỏ | Sửa bản thành "cả hai" ở `defects.md` và triage; xét lại ghi chú "có thể chung nguyên nhân với BUG-02" (BUG-02 cũng có ở cả hai bản) |

## B. Thiếu sót

| # | Vấn đề | Bằng chứng | Mức | Đề xuất |
|---|---|---|---|---|
| B-01 | BUG-06 không có dòng lý do severity (Low) ở chi tiết; mục 4 của triage chỉ ghi lý do priority | `defects.md` mục BUG-06; `triage.md` mục 4 | Nhỏ | Thêm lý do Low theo C-16 và xét yếu tố "bản ghi nghiệp vụ sai được lưu lại" (N-01) |
| N-01 | Ca 3lQlCK gửi `slug` là chuỗi 43 chữ số 0 và nhận về `"slug":0`: có thể giá trị lưu ở CSDL đã bị đổi (không chỉ kiểu khi trả về). `repro-manual.txt` dùng slug `so-khong` nên không kiểm điểm này | `junit.xml` with-bugs, ca 3lQlCK, `[201] {"name":0,"slug":0,"id":22}` | Nghi ngờ | Trên bản vừa seed, `POST /brands` với slug `00` rồi `GET`: slug trả `"00"` hay `0`; nếu dữ liệu đổi khi lưu thì BUG-06 thuộc ngoại lệ C-16, severity xét lại |
| N-02 | BUG-04 ghi bản "with-bugs", nhưng sprint5 cũng có `ST101 PUT /products/{productId}` (thân có khoá lạ cùng trường sai kiểu); reviewer không gửi `PUT` nên chưa biết khoá lạ đơn thuần có làm sprint5 trả 500 không | `junit.xml` sprint5, ST101 `PUT /products/{productId}` (ca 5ItAbE) | Nghi ngờ | Gửi thân `{"": null}` lên `PUT /categories/<id>` của sprint5 trên bản vừa seed; 500 thì sửa bản thành "cả hai" |

## C. Không nhất quán giữa các file

| # | Vấn đề | Bằng chứng | Mức | Đề xuất |
|---|---|---|---|---|
| C-01 | Tiêu đề bug không theo dạng `[Chức năng] hành vi sai` của CK-DEF-04 | Bảng đầu `defects.md` (vd "Lọc khoảng giá rỗng `between=&sort=0` trả 500") | Nhỏ | Thêm tiền tố chức năng, vd "[Danh sách sản phẩm] Lọc khoảng giá rỗng trả 500" |
| C-02 | BUG-06 ghi bản "chỉ with-bugs", dòng `ST108 POST /brands` của triage ghi "cả hai" (từ ca 409 `spec-drift` chung chữ ký); người đọc thấy hai file nói ngược nhau | `defects.md` bảng đầu; `triage.md` mục 2; `diff-versions.md` | Nhỏ | Ghi chú ở bug hay triage rằng "cả hai" thuộc chữ ký, bug chỉ có ở with-bugs (theo `repro-manual.txt`, sprint5 trả `"0"`) |

## D. Sai kỹ thuật / sai chuẩn

| # | Vấn đề | Bằng chứng | Mức | Đề xuất |
|---|---|---|---|---|
| D-01 | Priority không theo bảng tiêu chí của kế hoạch test: `docs/ke-hoach-kiem-thu.md` mục 5.1 ghi "P1 = lọc, tìm kiếm trả sai dữ liệu khách nhìn thấy", nhưng BUG-09 (tìm kiếm), BUG-10, BUG-11 (lọc) là P2, không có lý do lệch. Cùng mục ghi "High = … lọc trả sai dữ liệu", BUG-11 (lọc theo hãng lẫn sản phẩm cho thuê) là Medium. 9/11 bug trùng cặp mặc định, dấu hiệu C-16 cảnh báo | `defects.md` bảng đầu; `triage.md` mục 4 (chỉ ghi "oracle Q10", không lý do severity); C-16 "Chọn theo bảng tiêu chí viết sẵn trong kế hoạch test" | Lớn | Người được ủy quyền HITL #3 chấm lại priority BUG-09, 10, 11 theo mục 5.1 (hay sửa ví dụ của mục 5.1 nếu nó sai, kèm lý do), xét lại severity BUG-11; ghi lý do ở bug và "Lịch sử thay đổi" của `defects.md`; cập nhật báo cáo mục 8 |
| D-02 | RTM gắn bug theo TC thay vì theo AC của bug: TC-004 phủ AC-1 và AC-5 nên AC-5 liệt kê BUG-01 → BUG-07 (AC-1) và AC-1 liệt kê BUG-08 (AC-5). AC-1, AC-5 "Đạt" khi có 8 bug mở, gồm BUG-08 Critical, mà `rtm.md` không có dòng nào báo điều này. Báo cáo mục 5 xử lý đúng (ghi rõ vì sao RTM ghi "Đạt", AC đạt thật 4/8), nhưng ai đọc riêng `rtm.md` sẽ hiểu sai; `rtm.md` cũng sẽ đổi sau lần chính thức mới (`review-executor.md` D-02) | `rtm.md` mục "Theo AC"; cột AC của `defects.md`; `docs/bao-cao-hoan-tat.md` mục 5 | Lớn | Không sửa tay `rtm.md`: sửa `build_rtm.py` để gắn bug theo cột AC của `defects.md` và để AC có bug mở không là "Đạt" (hay thêm cột "Bug mở"), sinh lại sau lần chính thức mới; nếu không sửa script ở đợt này thì ghi giới hạn vào `docs/ai-log.md` và giữ lời giải thích ở báo cáo mục 5 |

## E. Đề xuất quy trình

| # | Vấn đề | Bằng chứng | Mức | Đề xuất |
|---|---|---|---|---|
| E-01 | Cột "Bản" của bug được suy từ `diff_versions.py`, mà công cụ này ghi "không so được" khi sprint5 không có ca được nhận; hai bug ghi sai bản (A-01, A-02) | `diff-versions.md`: `/related` "không so được" | Nhỏ | Không tính vào số phát hiện. Bug report gọi lại lệnh `curl` lên bản kia trước khi ghi cột "Bản" (với operation id ULID thì dùng id thật của sprint5) |
| E-02 | BUG-09 dựa trên oracle Q12, đã xác nhận 2026-12-25 (lúc soát còn chờ chủ đồ án xác nhận, hạn 2027-01-08); rủi ro đã ghi ở `docs/ai-log.md` #5 | `q-and-a.md` "Tổng hợp"; `reviews/pm/20261225-kickoff.md` PM-20261225-2 | Nhỏ | Không tính vào số phát hiện. Ghi ở BUG-09 rằng bug phụ thuộc xác nhận Q12; đảo câu trả lời thì đóng hay sửa bug |

## Việc cần làm trước khi sang bước sau (xếp theo mức độ)

1. Lớn (A-01): sửa BUG-03 (tiêu đề, bản, biến thể, xét lại severity).
2. Lớn (D-01): chấm lại priority BUG-09, BUG-10, BUG-11 và severity BUG-11 theo kế hoạch test mục 5.1, ghi lý do.
3. Lớn (D-02): sửa cách RTM gắn bug và kết luận AC (script, không sửa tay), sinh lại sau lần chính thức mới; hay ghi giới hạn ở ai-log.
4. Nhỏ (A-02, B-01, C-01, C-02): sửa bản BUG-05, lý do severity BUG-06, tiêu đề, ghi chú cột "Bản".
5. Nghi ngờ (N-01, N-02): kiểm slug số của BUG-06 và khoá lạ trên sprint5 của BUG-04 trên bản vừa seed.

## Xử lý sau review

| # | Xử lý | Ghi chú |
|---|---|---|
| A-01 | Sửa | BUG-03 đổi tiêu đề (mọi id không tồn tại), bản "cả hai", thêm `repro-manual.txt` (8091 `/products/200/related` 500 có stack trace, 8092 500, `GET /products/200` 404), 2/2 |
| D-01 | Sửa | BUG-11 High (lọc trả sai dữ liệu, kế hoạch mục 5.1); ví dụ P1 của kế hoạch mục 5.1 trái tiêu chí P1 của C-16 nên sửa (kế hoạch v1.1), BUG-09 → BUG-11 giữ P2 có lý do ở `triage.md` mục 4 |
| D-02 | Ghi giới hạn | Không sửa tay `rtm.md`; giới hạn của `build_rtm.py` ghi `docs/ai-log.md` #6, báo cáo hoàn tất mục 5; đề xuất sửa script ghi ở bài học về kit |
| A-02 | Sửa | BUG-05 "cả hai" ở `defects.md` và triage; ghi chú chung nguyên nhân với BUG-02 cập nhật |
| B-01 | Sửa | BUG-06 có lý do severity; nâng Medium theo yếu tố điều chỉnh của C-16 (xem N-01) |
| C-01 | Sửa | Tiêu đề 11 bug dạng `[Chức năng] hành vi sai` |
| C-02 | Sửa | BUG-06 và dòng triage ghi rõ "cả hai" là của chữ ký (ca 409), bug chỉ ở with-bugs |
| N-01 | Kiểm, sửa | Slug `"007"` đọc lại thành `7` trên with-bugs 2/2 (sprint5 giữ `"007"`): BUG-06 mở rộng, Medium |
| N-02 | Kiểm | `PUT /products`, `PUT /brands` thân `{"": null}` trên sprint5 trả 200 (with-bugs 500): BUG-04 chỉ ở with-bugs |
