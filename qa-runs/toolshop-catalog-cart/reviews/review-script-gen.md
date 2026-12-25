# Review: script-gen, toolshop-catalog-cart

Biên bản soát bước 3 (testware, lần nháp, triage nháp) của feature toolshop-catalog-cart; tự soát trong phiên của orchestrator, chưa độc lập.

- **Ngày · Reviewer**: 2026-12-25 · orchestrator (vai qa-reviewer, tự soát, chưa độc lập)
- **Phiên bản soát**: cây làm việc trước commit test (sau `dd545c8`)
- **Kết luận**: Đạt
- **Số phát hiện**: Nghiêm trọng 0, Lớn 0, Nhỏ 1, Nghi ngờ 0
- **Phạm vi · Nguồn đối chiếu**: `tests/properties/toolshop-catalog-cart/`, `tests/negative-controls/toolshop-catalog-cart/`, `fuzz/scope.json`, `triage.md`; hồ sơ nháp `run-20261225T034205Z`, `run-20261225T035056Z`

Lý do kết luận: máy kiểm 0 lỗi, lần nháp có kết cục hợp lệ, NC đỏ đúng chỗ, mọi chữ ký trong phạm vi triage có dòng; phát hiện duy nhất là Nhỏ. Lý do tự soát: luật trước lần chính thức là luật máy kiểm (pipeline mục 5.2) và các tiêu chí đều đo bằng script; soát độc lập dồn vào bước 4 + 6 + 7 và review cuối (`docs/ai-log.md` #4).

## Phạm vi và cách kiểm (đã chạy / mở / đo những gì)

- `python -m pytest` 114 passed; `check_fuzz.py` 0 lỗi 0 cảnh báo; `check_docs.py` 0 lỗi 0 cảnh báo.
- Nháp đủ ba phần, hai bản (`run-20261225T034205Z`, `failed`, mã 1): with-bugs 6 TC thuộc tính (PR-6, PR-7a, PR-7b đỏ), fuzz 20 / 20 operation, 1 241 ca, 42 chữ ký (41 chưa triage lúc đó), NC-1, NC-2, NC-3 đỏ đúng chỗ; sprint5 7 TC thuộc tính xanh, fuzz 25 / 25 operation, 38 chữ ký, NC-4 đỏ đúng chỗ.
- Sau khi viết `triage.md`: nháp `--part=fuzz --version=with-bugs` (`run-20261225T035056Z`) `passed`, 41 chữ ký đều có dòng; `report.untriaged` rỗng.

## Checklist (mục 5: mã CK, Đạt / Không đạt + bằng chứng)

| Mã | Kết quả | Bằng chứng |
|---|---|---|
| CK-FZ-09 | Đạt | Không file test nào gọi Schemathesis; lệnh dựng từ `fuzz/scope.json` (`scripts/lib/scope.py`), báo cáo vào thư mục mới rỗng |
| CK-FZ-10 | Đạt | `check_fuzz.py` trên thư mục st của lần nháp không có nhóm lỗi; 20 operation chọn = phạm vi; seed 42, `-n` 50, bốn pha |
| CK-FZ-11 | Đạt | `fuzz/hooks.py` của code mẫu không đổi (`refresh_interval=240`, đọc `TS_EMAIL`, `TS_PASSWORD`) |
| CK-FZ-12 | Đạt | Mọi test có `@pytest.mark.tc`, `@pytest.mark.version("with-bugs", "sprint5")` hay một bản; không `settings(...)` trong test; gọi API qua fixture `api` (PR-5 qua `TS_BASE` đã kiểm bằng fixture `_guarded`); không skip |
| CK-FZ-13 | Đạt | NC chạy tiến trình con, seed lại, bản sao tạm của đặc tả (NC-1), proxy trong mạng compose (NC-2) |
| CK-FZ-14 | Đạt | Hồ sơ nháp có thời điểm seed trước mỗi phần và mỗi NC |
| CK-FZ-15 | Đạt | 41 chữ ký có dòng đủ cột; chữ ký `reference` của sprint5 và khảo sát `ST202 POST /products` không có dòng (đúng phạm vi) |

## A. Phát hiện mới (đã kiểm chứng trên sản phẩm thật)

Không có ngoài ứng viên bug đã ghi ở `triage.md`.

## B. Thiếu sót

| # | Vấn đề | Bằng chứng | Mức | Đề xuất |
|---|---|---|---|---|
| B-01 | Thuộc tính dùng `data.draw` (PR-6) làm Hypothesis cảnh báo "overly large repr" vì fixture `catalogue` nằm trong đối số | log pytest của lần chạy thử | Nhỏ | Giữ: chỉ là cảnh báo, ví dụ thu nhỏ vẫn in đủ nhãn `product`, `word`, `prefix`, `case` |

## C. Không nhất quán giữa các file

Không có.

## D. Sai kỹ thuật / sai chuẩn

Không có.

## E. Đề xuất quy trình

Không có.

## Việc cần làm trước khi sang bước sau (xếp theo mức độ)

- Không có việc chặn; luật mục 5.2 cho phép lần chính thức sau khi commit cây sạch.

## Xử lý sau review

| # | Xử lý | Ghi chú |
|---|---|---|
| B-01 | Giữ | Lý do ở bảng B |
