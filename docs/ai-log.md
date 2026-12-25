# Nhật ký dùng AI (AI usage log)

Nhật ký dùng AI: AI đã làm gì, sai ở đâu, người kiểm soát thế nào.

- **Công cụ**: Claude Code (phiên orchestrator, agent con soát độc lập); không dùng công cụ MCP
- **Số mục**: 9 (#1 → #9)
- **Cách ghi**: mỗi mục một dòng ở "Tổng hợp"; mục quan trọng có thêm phần "Chi tiết"

## Tổng hợp

| # | Ngày | Việc | AI đóng góp | Sai sót / rủi ro phát hiện | Kiểm soát của người |
|---|---|---|---|---|---|
| 1 | 2026-12-25 | Mở đồ án từ kit v0.3.0-dev+75e6d7f, topic `api-fuzzing-schemathesis` | Copy kit bằng `kickoff-copy.mjs` (89 file), điền phiếu setup-env bằng script (chép cột ví dụ sang cột giá trị, 23 dòng, đọc lại sau khi ghi), bước 0: `.venv`, đặc tả 2/2 đúng SHA-256, hai bản healthy, smoke nháp bộ mẫu `passed` | – | Chủ đồ án duyệt phạm vi trong lời giao việc; cổng ủy quyền |
| 2 | 2026-12-25 | Gỡ bộ mẫu `example` sau smoke | Gỡ bốn phần trong cùng commit theo tooling mục 6 | Test đơn vị `test_property_guards_fail_on_empty_data` nạp file của bộ mẫu nên đỏ sau khi gỡ | Sửa hai đường dẫn của test đơn vị sang feature của đồ án (chi tiết #2) |
| 3 | 2026-12-25 | Bước 1: khám phá chỉ đọc, câu hỏi | Khoảng 170 `GET` qua `check_target.py`, O-01 → O-13, Q1 → Q17 | Đề xuất Q12 ban đầu trùng hành vi đã quan sát ở sprint5 (oracle từ hành vi); thiếu câu về sản phẩm cho thuê trong tìm kiếm và quyền ghi | qa-reviewer độc lập (agent con) bắt được, Q12 viết lại theo nghiệp vụ, thêm Q16, Q17 (chi tiết #3) |
| 4 | 2026-12-25 | Cách soát | Intake tự soát trong phiên (cổng ủy quyền, không câu blocking); bước 1, bước 2 + kế hoạch + review khởi động PM, bước 4 + 6 + 7, review cuối do agent con soát độc lập | Gộp lượt soát để giảm chi phí; giới hạn ghi ở từng biên bản | Chủ đồ án xác nhận cổng ủy quyền trước 2027-01-08; đã xác nhận 2026-12-25 (#9) |
| 5 | 2026-12-25 | Lần chính thức trước khi chủ đồ án xác nhận cổng | Đi tiếp theo lời giao việc (chạy trọn pipeline, commit cục bộ) | Review khởi động PM-1, PM-2: câu trả lời oracle Q12, Q16 (và Q3, Q4, Q10) có thể bị đảo sau lần chính thức | Rủi ro làm lại được chấp nhận và ghi ở kế hoạch test mục 11; chủ đồ án xác nhận trước khi công bố repo; đã xác nhận 2026-12-25, rủi ro đóng (#9) |
| 6 | 2026-12-25 | RTM sinh bằng `build_rtm.py` | AC-1, AC-5 ghi "Đạt" dù có 8 bug mở (gồm BUG-08 Critical); bug gắn theo TC nên hiện ở mọi AC của TC-004 | Giới hạn của script (review bước 6 + 7 D-02) | Không sửa tay `rtm.md`; báo cáo hoàn tất mục 5 ghi kết luận AC theo bug đang mở (4/8) |
| 7 | 2026-12-25 | Lần chính thức thứ nhất | Hồ sơ `run-20261225T035506Z` mang đường dẫn tuyệt đối của máy chạy (khối "Explanation:" của Hypothesis ở NC-3); `check_docs.py` luật 7 không bắt vì JSON escape `\\` | qa-reviewer bước 4 (D-01) và quét riêng tư trước commit | Sửa testware, chạy lần chính thức mới `run-20261225T043259Z`; hồ sơ cũ không commit |
| 8 | 2026-12-25 | Cassette công bố | Trang lỗi debug HTML trong `vcr-failures.yaml` (1 with-bugs, 4 sprint5) chứa mã nguồn PHP của Toolshop | review cuối (A-01) | `tools/strip_debug_pages.py` gỡ thân trang lỗi, đặt ngoài `scripts/` để mã băm code của lần chính thức không đổi; `compare_draft.py`, `repro.py` vẫn chạy |
| 9 | 2026-12-25 | Ghi xác nhận của chủ đồ án | Điền ngày xác nhận bốn cổng, sửa trạng thái ở kế hoạch, báo cáo, bug, triage; thêm mục theo dõi ở review cuối và review đóng đợt; sinh lại RTM, chạy kiểm CI cục bộ | Không sửa code, test hay hồ sơ lần chính thức: mã băm code và RTM giữ nguyên | Chủ đồ án xác nhận bốn cổng HITL #0 → #3, kế hoạch 1.1, 11 bug; quyết giữ dữ liệu mẫu trong cassette (N-01); chấp nhận rủi ro tồn dư Q17, giỏ hàng chỉ trên sprint5 |

## Chi tiết

### #2: Test đơn vị phụ thuộc bộ mẫu

- **Chuyện xảy ra**: sau khi gỡ `qa-runs/example`, `tests/properties/example`, `tests/negative-controls/example` và `features.example` của `fuzz/scope.json`, `python -m pytest` cho `1 failed, 113 passed`.
- **Phát hiện**: orchestrator, chạy test đơn vị sau khi gỡ.
- **Xử lý**: đổi đường dẫn trong `tests/unit/test_checkers.py` sang `tests/properties/toolshop-catalog-cart/` (hai test chặn dữ liệu rỗng cùng tên); 114 passed. Đây là sửa file "không chỉnh" của tooling mục 6, ghi để mang về kit.
- **Bài học**: gỡ bộ mẫu phải kèm chạy lại test đơn vị trước commit.
- **Phạm vi**: riêng topic

### #3: Oracle tìm kiếm suýt lấy từ hành vi

- **Chuyện xảy ra**: đề xuất Q12 ban đầu (khớp đầu từ, bỏ từ nối, từ khoá ≥ 3 ký tự) trùng đúng hành vi đã đo của sprint5.
- **Phát hiện**: review bước 1 (D-01, A-01).
- **Xử lý**: Q12 tách hai chiều (kết quả chứa từ khoá trong tên; không bỏ sót tên có từ bắt đầu bằng từ khoá), mỗi điểm có lý do nghiệp vụ, điểm trùng hành vi ghi rõ để chủ đồ án xác nhận; thêm Q16, Q17.
- **Bài học**: câu hỏi về quy tắc có nhiều chiều (tìm kiếm) phải tách chiều trước khi trả lời.
- **Phạm vi**: riêng topic

## Ghi chú

- Mục đích: AI được dùng có kiểm soát. Mọi kết quả AI đều được kiểm chứng trước khi chấp nhận.
