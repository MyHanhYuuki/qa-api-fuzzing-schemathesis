# Review: test-plan, đồ án qa-api-fuzzing-schemathesis

Biên bản review kế hoạch kiểm thử cấp repo của đồ án, soát ở họp khởi động.

- **Ngày · Reviewer**: 2026-12-25 · qa-reviewer
- **Phiên bản soát**: dd545c8 cộng cây làm việc chưa commit
- **Kết luận**: Đạt
- **Số phát hiện**: Nghiêm trọng 0, Lớn 0, Nhỏ 7, Nghi ngờ 0
- **Phạm vi · Nguồn đối chiếu**: `docs/ke-hoach-kiem-thu.md`; `intake.md`, `fuzz-plan.md`, `q-and-a.md` của `toolshop-catalog-cart`, `CLAUDE.md`, `docs/qa-kit/rules-core.md` C-16; CK-PLAN-01 → 04

Lý do kết luận: mục tiêu, rủi ro, tiêu chí, RACI và cổng đều có và khớp hồ sơ của feature; chỉ còn phát hiện Nhỏ về lý do ngoài phạm vi, rủi ro tồn dư, ngưỡng và câu chữ.

## Phạm vi và cách kiểm (đã chạy / mở / đo những gì)

- Đọc hết `docs/ke-hoach-kiem-thu.md` (186 dòng), đối chiếu từng con số, mã PR, cổng với `intake.md`, `fuzz-plan.md`, `q-and-a.md`, `fuzz/scope.json`, `test-cases.csv`, `CLAUDE.md`.
- Tính lại K × A của bảng rủi ro mục 3: Giỏ hàng 3 × 3 = 9 Cao, Lọc 3 × 2 = 6 Cao, CRUD 2 × 3 = 6 Cao, Đọc chi tiết 1 × 2 = 2 Thấp: đúng thang mục 3.
- Kiểm có mặt các file được trỏ: `README.md` không có ở gốc repo (C-03 dưới).
- `check_docs.py`: 0 lỗi trên toàn repo.

## Checklist (mục 5: mã CK, Đạt / Không đạt + bằng chứng)

| Mã | Kết quả | Bằng chứng |
|---|---|---|
| CK-PLAN-01 | Đạt (có Nhỏ) | Mục tiêu mục 1; phạm vi trong trỏ `intake.md` mục 5, ngoài phạm vi liệt kê ở mục 4; feature có mã `toolshop-catalog-cart`, người duyệt ở nhãn đầu. Ngoài phạm vi chưa ghi lý do (B-01) |
| CK-PLAN-02 | Đạt (có Nhỏ) | Bảng mục 3 có K, A, mức, kỹ thuật; mức Cao có thuộc tính hay state machine, mức Thấp chỉ fuzz; priority TC suy từ rủi ro khớp `test-cases.csv` (thuộc tính, TC-004 `high`; TC-005, NC `medium`). Thiếu rủi ro tồn dư (B-02) |
| CK-PLAN-03 | Đạt (có Nhỏ) | Mục 7 có tiêu chí bắt đầu, hai nhóm kết thúc, tạm dừng, chạy lại; ngân sách request "không giới hạn" có lý do (loopback riêng). Thời gian CI không có số, ngưỡng FG-05 không trỏ (B-03) |
| CK-PLAN-04 | Đạt (có Nhỏ) | Mục 5.1 trỏ C-16, có ví dụ severity của đồ án; RACI mục 9, bảng cổng mục 10 ghi rõ người quyết từng HITL. Priority chưa có ví dụ của đồ án (B-04) |

## A. Phát hiện mới (đã kiểm chứng trên sản phẩm thật)

Không có: kế hoạch không có khẳng định về hành vi hệ thống cần kiểm trên đích.

## B. Thiếu sót

| # | Vấn đề | Bằng chứng | Mức | Đề xuất |
|---|---|---|---|---|
| B-01 | Ngoài phạm vi không có lý do (CK-PLAN-01) | `docs/ke-hoach-kiem-thu.md` mục 4 dòng "Ngoài phạm vi" | Nhỏ | Thêm lý do ngắn: lời giao việc chỉ gồm danh mục và giỏ hàng; tải và hiệu năng thuộc topic khác; route ngoài đặc tả để đợt bảo mật |
| B-02 | Rủi ro tồn dư chưa ghi: ghi danh mục không token (Q17) không có test ở đợt này dù CRUD xếp Cao vì A = 3 (xác thực); giỏ hàng (Cao) chỉ kiểm trên sprint5, không có đối chiếu hai bản | Mục 3 dòng CRUD chỉ nêu `ignored_auth` cho `DELETE`; `fuzz-plan.md` mục 6 ý 1 và ý cuối; `q-and-a.md` Q17 | Nhỏ | Thêm hai dòng rủi ro tồn dư ở mục 3 hay mục 11, trỏ `fuzz-plan.md` mục 6, để báo cáo hoàn tất nêu lại |
| B-03 | Ngưỡng đo được chưa đủ: không có số cho thời gian CI; ngưỡng số ca FG-05 (400, 500) chỉ ở `fuzz-plan.md`, kế hoạch không trỏ | Mục 5 "Chiến lược hồi quy theo CI", mục 7 | Nhỏ | Ghi thời gian CI tối đa mong đợi (ví dụ theo lần nháp đầu) và trỏ `fuzz-plan.md` mục 2 cho ngưỡng FG-05 |
| B-04 | Priority chỉ ghi "P1 → P3 theo C-16", không có ví dụ của đồ án như severity; C-16 đòi đồ án chép khung và thay ví dụ bằng giá trị của mình | Mục 5.1 ý 2; `docs/qa-kit/rules-core.md` C-16 đoạn sau quy tắc | Nhỏ | Thêm ví dụ: P1 = sai tổng tiền giỏ hàng, ghi danh mục không cần token; P2 = lọc, sắp xếp, tìm kiếm trả sai, 5xx của operation chính; P3 = thiếu header `Allow`, schema lệch không ảnh hưởng client |

## C. Không nhất quán giữa các file

| # | Vấn đề | Bằng chứng | Mức | Đề xuất |
|---|---|---|---|---|
| C-01 | Nhãn đầu ghi kế hoạch "đã duyệt ở HITL #1 (ủy quyền)", nhưng phạm vi ủy quyền HITL #1 ở `q-and-a.md` chỉ gồm trả lời câu hỏi và chốt thuộc tính, không gồm duyệt kế hoạch; RACI mục 9 không có dòng kế hoạch test | Dòng nhãn "Người duyệt", "Trạng thái"; `q-and-a.md` bảng "Cổng ủy quyền" dòng HITL #1 | Nhỏ | Ghi trạng thái "chờ chủ đồ án xác nhận" hay thêm "duyệt kế hoạch test" vào phạm vi ủy quyền (việc của chủ đồ án, xem review khởi động của project-manager) |
| C-02 | Lịch mục 8 xếp mọi bước trong ngày 2026-12-25, trong khi tiêu chí kết thúc nhóm 1 đòi ngày xác nhận của chủ đồ án cho bốn cổng, hạn 2027-01-08; lịch không có mốc xác nhận | Mục 7 nhóm 1; mục 8; phụ lục bảng "Việc cần làm" | Nhỏ | Thêm mốc "chủ đồ án xác nhận bốn cổng, hạn 2027-01-08" vào mục 8; báo cáo hoàn tất ghi chưa hoàn tất nhóm 1 tới lúc đó |
| C-03 | Kế hoạch trỏ `README.md` (nhãn "Liên quan", mục "Ghi chú") nhưng repo chưa có file này | `ls` gốc repo không có `README.md`; `CLAUDE.md` mục "Cấu trúc" cũng không nhắc | Nhỏ | Tạo `README.md` trước khi công khai repo, hay tạm bỏ hai chỗ trỏ |

## D. Sai kỹ thuật / sai chuẩn

Không có phát hiện.

## E. Đề xuất quy trình

Không có đề xuất mới.

## Việc cần làm trước khi sang bước sau (xếp theo mức độ)

1. Nhỏ: B-01 → B-04, C-01 → C-03; sửa trước báo cáo hoàn tất được, không chặn lần chính thức. Orchestrator tự kiểm từng dòng theo luật lượt 2.

## Xử lý sau review

| # | Xử lý | Ghi chú |
|---|---|---|
| B-01 | Sửa | Mục 4 ghi lý do từng nhóm ngoài phạm vi |
| B-02 | Sửa | Mục 11 thêm rủi ro còn lại (Q17, giỏ hàng một bản) |
| B-03 | Sửa | Mục 5 thêm thời gian CI ước lượng và trỏ ngưỡng FG-05 |
| B-04 | Sửa | Mục 5.1 thêm ví dụ priority của đồ án |
| C-01 | Sửa | Trạng thái: chờ chủ đồ án duyệt, hạn 2027-01-08 |
| C-02 | Sửa | Mục 8 thêm mốc xác nhận của chủ đồ án |
| C-03 | Sửa | `README.md` viết ở bước 9 (trang đầu của repo) |
