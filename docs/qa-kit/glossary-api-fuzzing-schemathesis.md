# Thuật ngữ fuzz API và kiểm thử dựa trên thuộc tính (glossary-api-fuzzing-schemathesis)

Thuật ngữ riêng của topic `api-fuzzing-schemathesis`; thuật ngữ chung ở `glossary-core.md`.

- **Dùng khi**: gặp thuật ngữ lạ trong quy tắc, pipeline, checklist của topic
- **Nguồn**: trang chính thức ghi ở [sources-core.md](sources-core.md) mục 2.17; định nghĩa viết lại bằng lời của kit
- **Phiên bản công cụ**: Schemathesis 4.36, Hypothesis 6.178 (bản ghim ở [tooling-api-fuzzing-schemathesis.md](tooling-api-fuzzing-schemathesis.md) mục 1)

## Thuật ngữ

| Thuật ngữ | Nghĩa trong kit | Ví dụ trong topic |
|---|---|---|
| Fuzz API theo đặc tả (specification-based API fuzzing) | Công cụ đọc đặc tả OpenAPI, sinh request hợp lệ và không hợp lệ cho từng operation, kiểm phản hồi theo đặc tả. Mã quy tắc `FZ-nn` lấy từ "fuzzing" | Schemathesis trên 20 operation danh mục |
| Kiểm thử dựa trên thuộc tính (property-based testing) | Viết một thuộc tính luôn đúng thay vì từng ví dụ; thư viện sinh nhiều đầu vào và thu nhỏ ca sai | PR-2: giá không giảm qua mọi trang |
| Thuộc tính (property) | Mệnh đề phải đúng với mọi đầu vào hợp lệ, có oracle từ requirement hay câu trả lời | `PR-1`, `PR-2`, `PR-5` của bộ mẫu; `PR-3`, `PR-4`, `PR-6` là ví dụ đồ án thêm |
| Thu nhỏ (shrinking) | Khi có ca sai, thư viện tìm ví dụ nhỏ nhất vẫn sai để người đọc thấy nguyên nhân | NC-3 thu nhỏ về `brand=None, page=1` |
| State machine (máy trạng thái) | Test sinh chuỗi thao tác (quy tắc) và kiểm bất biến sau mỗi bước, so với mô hình tham chiếu viết trong test | PR-5 giỏ hàng: tạo, thêm, đổi số lượng, xoá |
| Mô hình tham chiếu | Cách tính trong test của trạng thái mong đợi, viết theo câu trả lời requirement | Số lượng cộng dồn khi thêm cùng sản phẩm |
| Bất biến (invariant) | Điều kiện kiểm sau mỗi bước của state machine | Số lượng từng sản phẩm của giỏ khớp mô hình |
| Profile `official` | Bộ settings của Hypothesis cho lần chính thức: tất định, không dùng ví dụ lưu từ lần trước, số ví dụ và số bước cố định | `derandomize=True`, `database=None` |
| Operation | Một cặp method + path của đặc tả | `GET /products/{productId}` |
| Check | Một loại kiểm của Schemathesis trên mỗi phản hồi | `not_a_server_error`, `response_schema_conformance` |
| Mã ST | Mã của loại lỗi trong báo cáo Schemathesis; `st explain <mã>` giải thích | ST101 lỗi máy chủ, ST108 sai schema phản hồi |
| Pha (phase) | Cách sinh ca của Schemathesis: ví dụ trong đặc tả, phủ biên, sinh ngẫu nhiên, chuỗi nhiều bước | `examples`, `coverage`, `fuzzing`, `stateful` |
| Chữ ký | Cặp (mã ST, operation): đơn vị của triage, so nháp / chính thức, so hai bản | `ST101 GET /products` |
| Triage | Xếp loại mỗi chữ ký vào một trong năm loại | `real-bug`, `spec-drift`, `test-issue`, `noise`, `duplicate` |
| Lệch đặc tả (spec drift) | Hành vi hợp lý nhưng đặc tả nói khác hay mơ hồ; là câu hỏi, chưa phải bug | 409 có thân khớp nhiều nhánh `oneOf` |
| Seed | Số khởi tạo bộ sinh ngẫu nhiên; cùng seed, cùng cấu hình, cùng trạng thái CSDL thì cùng ca | `--seed 42` |
| `-n` (`--max-examples`) | Số ví dụ tối đa Schemathesis sinh cho mỗi operation ở pha sinh | `-n 50` |
| Cassette VCR | File YAML ghi mọi request và phản hồi của lần chạy kèm id ca; nguồn của lệnh tái hiện | `repro.py` đọc theo id ca |
| Báo cáo JSON | Báo cáo tóm tắt của Schemathesis (operation chọn, pha, số ca, lỗi theo mã, cảnh báo, tỉ lệ ca được nhận); nguồn của máy kiểm | `report.json` |
| Tỉ lệ ca được nhận (valid rate) | Phần ca operation nhận (2xx) so với bị từ chối; bằng 0 là operation chưa được kiểm thật | Operation sprint5 chỉ nhận 404 |
| Hook xác thực | Hàm Python Schemathesis gọi để lấy token, có khoảng làm mới | `@schemathesis.auth(refresh_interval=240)` |
| Baseline | Danh sách lỗi đã chấp nhận của Schemathesis; kit không dùng cho lần chính thức vì đổi đường khám phá | `--baseline` (FZ-08) |
| Bản with-bugs, bản sạch | Hai bản của hệ thống mẫu: một bản có lỗi cài sẵn, một bản không | `sprint5-with-bugs`, `sprint5` |
| So hai bản | So chữ ký của hai bản trên giao operation; bằng chứng phụ, không phải oracle | `diff_versions.py` |
| ULID | Id dạng chuỗi sắp theo thời gian, sinh mới mỗi lần seed; công cụ gần như không đoán trúng | Id của bản sprint5 |
| Cách báo đạt sai (false green) | Lần chạy ra "đạt" mà không chứng minh gì; mã `FG-nn` | FG-06: operation chỉ nhận 404 |

## Nguồn

- Định nghĩa viết lại từ tài liệu Schemathesis và Hypothesis đọc 2026-12-25 ([sources-core.md](sources-core.md) mục 2.17); ví dụ từ lần thăm dò của topic 2026-12-24 (K).
