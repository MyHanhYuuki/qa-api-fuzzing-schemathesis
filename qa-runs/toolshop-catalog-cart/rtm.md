# RTM của feature toolshop-catalog-cart

Ma trận truy vết AC → TC → kết quả lần chạy chính thức hợp lệ → bug, sinh bằng `scripts/build_rtm.py`; không sửa tay.

- **Lần chạy đọc được**: 1, hợp lệ chính thức 1
- **Lần chạy chính thức mới nhất**: run-20261225T043259Z, commit be2c3d0daf1f585dee49303bb2cb61aeae423194, kết cục failed
- **Bug**: 11 ở defects.md
- **AC**: 8; TC 13
- **Luật**: mọi test của TC trong mọi lần chạy chính thức hợp lệ của code hiện tại, xấu nhất thắng

## Theo AC

| AC | TC | Kết quả TC | Kết luận AC | Bug |
|---|---|---|---|---|
| AC-1 | TC-004, TC-005, TC-006, TC-007 | Passed, Passed, Passed, Passed | Đạt | BUG-01 (Deferred); BUG-02 (Deferred); BUG-03 (Deferred); BUG-04 (Deferred); BUG-05 (Deferred); BUG-06 (Deferred); BUG-07 (Deferred); BUG-08 (Deferred) |
| AC-2 | TC-001, TC-008 | Passed, Passed | Đạt | – |
| AC-3 | TC-002 | Passed | Đạt | – |
| AC-4 | TC-003, TC-009 | Passed, Passed | Đạt | – |
| AC-5 | TC-004 | Passed | Đạt | BUG-01 (Deferred); BUG-02 (Deferred); BUG-03 (Deferred); BUG-04 (Deferred); BUG-05 (Deferred); BUG-06 (Deferred); BUG-07 (Deferred); BUG-08 (Deferred) |
| AC-6 | TC-010 | Passed | Đạt | – |
| AC-7 | TC-011 | Failed | Không đạt | BUG-09 (Deferred) |
| AC-8 | TC-012, TC-013 | Failed, Failed | Không đạt | BUG-10 (Deferred); BUG-11 (Deferred) |

## Chi tiết

| TC | Tiêu đề | Phần | Bản | Tham chiếu | Kết quả | Test đạt | Lần chạy | Bug | Ghi chú |
|---|---|---|---|---|---|---|---|---|---|
| TC-001 | PR-2 sắp xếp theo giá tăng qua các trang | properties | both | PR-2 | Passed | 4/4 | run-20261225T043259Z | – | – |
| TC-002 | PR-1 lọc theo khoảng giá | properties | both | PR-1 | Passed | 4/4 | run-20261225T043259Z | – | – |
| TC-003 | PR-5 giỏ hàng là state machine | properties | sprint5 | PR-5 | Passed | 1/1 | run-20261225T043259Z | – | – |
| TC-004 | FR-01 Schemathesis 20 operation danh mục của with-bugs | fuzz | with-bugs | FR-01 | Passed | 1/1 | run-20261225T043259Z | BUG-01 (Deferred); BUG-02 (Deferred); BUG-03 (Deferred); BUG-04 (Deferred); BUG-05 (Deferred); BUG-06 (Deferred); BUG-07 (Deferred); BUG-08 (Deferred) | – |
| TC-005 | FR-02 Schemathesis sprint5: 19 operation chung làm đối chiếu, khảo sát giỏ hàng | fuzz | sprint5 | FR-02 | Passed | 1/1 | run-20261225T043259Z | – | – |
| TC-006 | NC-1 đặc tả đòi trường giả thì ST108 đúng operation | negative | with-bugs | NC-1 | Passed | 1/1 | run-20261225T043259Z | – | – |
| TC-007 | NC-2 proxy trả 500 thì ST101 đúng operation | negative | with-bugs | NC-2 | Passed | 1/1 | run-20261225T043259Z | – | – |
| TC-008 | NC-3 oracle PR-2 đảo thì PR-2 đỏ, thu nhỏ | negative | with-bugs | NC-3 | Passed | 1/1 | run-20261225T043259Z | – | – |
| TC-009 | NC-4 mô hình giỏ sai thì PR-5 đỏ với chuỗi tối giản | negative | sprint5 | NC-4 | Passed | 1/1 | run-20261225T043259Z | – | – |
| TC-010 | PR-3 phân trang là phân hoạch của danh sách | properties | both | PR-3 | Passed | 4/4 | run-20261225T043259Z | – | – |
| TC-011 | PR-6 tìm kiếm theo tên, hai chiều | properties | both | PR-6 | Failed | 3/4 | run-20261225T043259Z | BUG-09 (Deferred) | – |
| TC-012 | PR-7a lọc theo hình thức thuê | properties | both | PR-7 | Failed | 3/4 | run-20261225T043259Z | BUG-10 (Deferred) | – |
| TC-013 | PR-7b lọc theo hãng, loại lá | properties | both | PR-7 | Failed | 3/4 | run-20261225T043259Z | BUG-11 (Deferred) | – |
