# Kế hoạch kiểm thử và họp khởi động (Test kickoff)

Kế hoạch kiểm thử của đồ án fuzz API danh mục và giỏ hàng Toolshop.

- **Phiên bản**: 1.1 · 2026-12-25
- **Người duyệt**: chủ đồ án (cổng ủy quyền cho orchestrator) · **Trạng thái**: đã duyệt 2026-12-25 (bản 1.1)
- **Phạm vi**: Toolshop release 2.5, API danh mục (products, brands, categories) và giỏ hàng (carts)
- **Khung**: ISO/IEC/IEEE 29119-3 (mẫu Test Plan), rút gọn
- **Liên quan**: `README.md`

## 1. Bối cảnh và mục tiêu kiểm thử

- Toolshop là cửa hàng dụng cụ mẫu dùng để luyện kiểm thử; bản `sprint5-with-bugs` cài sẵn lỗi, bản `sprint5` là bản sạch cùng đợt.
- Mục tiêu: tìm lỗi của API danh mục bằng fuzz theo đặc tả OpenAPI (mọi phát hiện được phân loại), kiểm quy tắc nghiệp vụ bằng thuộc tính sinh dữ liệu tự động, chứng minh bộ đo bắt được lỗi bằng đối chứng âm, và không có lần chạy nào báo đạt sai.
- Kết quả dùng làm hồ sơ công khai của đồ án: test, cấu hình, kết quả đã che token; không mã, đặc tả hay ảnh của Toolshop.

## 2. Hệ thống được test và tính năng

### 2.1 Toolshop

- **Bản công khai để tham khảo**: [testsmith-io/practice-software-testing](https://github.com/testsmith-io/practice-software-testing) release 2.5, commit `9e7736c3`; giấy phép "All rights reserved"
- **Môi trường chạy test**: hai bản chạy bằng ảnh Docker ghim digest trên máy test, `http://127.0.0.1:8091` (with-bugs), `http://127.0.0.1:8092` (sprint5); khác bản công khai vì giấy phép không cho host lại và fuzz ghi, xoá dữ liệu

| Feature | Nội dung | Bản |
|---|---|---|
| `toolshop-catalog-cart` | Fuzz 20 operation danh mục (triage), thuộc tính danh mục PR-1, PR-2, PR-3, PR-6, PR-7a, PR-7b; giỏ hàng PR-5 và khảo sát | with-bugs (triage), sprint5 (đối chiếu, giỏ hàng) |

## 3. Phân tích rủi ro và chiến lược theo tính năng

- **Khả năng (K)**: 3 khi luồng có nhiều tham số kết hợp (lọc, sắp xếp, phân trang, tìm kiếm) hay có trạng thái (giỏ hàng); 2 khi CRUD đơn giản; 1 khi chỉ đọc một bản ghi.
- **Ảnh hưởng (A)**: 3 = tiền (tổng giỏ hàng), xác thực, ghi sai dữ liệu; 2 = danh mục hiển thị sai làm khách chọn sai; 1 = thông báo lỗi, mã trạng thái lệch đặc tả.
- **Mức**: K × A = 1 – 2 Thấp, 3 – 4 Trung bình, 6 – 9 Cao.

| Phần | K | A | Mức | Kỹ thuật |
|---|---|---|---|---|
| Giỏ hàng (thêm, đổi số lượng, xoá, tổng tiền) | 3 | 3 | Cao | State machine (PR-5), khảo sát Schemathesis |
| Lọc, sắp xếp, phân trang, tìm kiếm danh mục | 3 | 2 | Cao | Thuộc tính PR-1, PR-2, PR-3, PR-6, PR-7a, PR-7b; fuzz |
| CRUD hãng, loại, sản phẩm (quản trị) | 2 | 3 | Cao | Fuzz đủ check, `ignored_auth` cho `DELETE` |
| Đọc chi tiết, sản phẩm liên quan | 1 | 2 | Thấp | Fuzz |

- **Độ sâu test**: mức Cao phủ đủ miền đầu vào nhỏ (hãng, trang) và mọi chuyển trạng thái giỏ; mức Thấp chỉ fuzz theo đặc tả.
- **Priority của TC suy từ rủi ro**: thuộc tính và lần chạy triage là `high`; lần chạy đối chiếu, NC là `medium`.

## 4. Phạm vi trong và ngoài

- **Trong phạm vi**: như `qa-runs/toolshop-catalog-cart/intake.md` mục 5.
- **Ngoài phạm vi**: người dùng, hoá đơn, thanh toán, yêu thích, báo cáo (không thuộc luồng danh mục, giỏ hàng); giao diện (topic chỉ API); route ngoài đặc tả (không thuộc 20 operation đã duyệt, chỉ ghi ứng viên); tải, hiệu năng (topic khác).
- **Trình duyệt / nền tảng**: không áp dụng (chỉ API).
- **Tải trên hệ thống dùng chung**: không áp dụng (bộ riêng, loopback).
- **Theo từng feature**: chi tiết ở `spec-review.md`, `viewpoint.csv` của feature.

## 5. Cách tiếp cận

- **Quy trình**: pipeline `[0a]` → `[9]` của `docs/qa-kit/pipeline-api-fuzzing-schemathesis.md`; qa-reviewer soát sau mỗi bước; HITL #0 → #3 ủy quyền cho orchestrator (mục 10).
- **Mức test**: kiểm thử hệ thống ở tầng API.
- **Loại test**: chức năng (quy tắc nghiệp vụ), tuân thủ đặc tả, xác thực ở mức `ignored_auth`.
- **Kỹ thuật thiết kế**: fuzz theo đặc tả (Schemathesis, bốn pha), kiểm thử dựa trên thuộc tính (Hypothesis), state machine, đối chứng âm; khám phá chỉ đọc ghi quan sát `O-xx` trước khi thiết kế.
- **Oracle**: requirement và câu trả lời đã duyệt trong `q-and-a.md`, không lấy từ hành vi hiện tại của hệ thống.
- **Bug đã biết**: thuộc tính đỏ giữ đỏ (lần chạy `failed`), chữ ký đã triage giữ trong `triage.md`; không skip, không nới oracle.
- **Tái hiện độc lập**: `scripts/repro.py` dựng `curl` từ cassette, gửi lại ≥ 2 lần trên bản vừa seed; thuộc tính đỏ tái hiện bằng ví dụ thu nhỏ và `curl` tương ứng.
- **Tự động hóa**: lệnh Schemathesis dựng từ `fuzz/scope.json`; máy kiểm `check_fuzz.py`, `check_docs.py`, test đơn vị FG-00 → FG-17 trước mỗi lần chạy.
- **Thời gian CI**: ước lượng 6 – 8 phút cho job `stack` (pipeline mục 12), chưa đo trên runner; ngưỡng số ca FG-05 ở `fuzz-plan.md` mục 2.
- **Chiến lược hồi quy theo CI**: mỗi push lên `main` và pull request: test đơn vị, máy kiểm, hai bản trên runner, lần nháp cùng seed và `-n` so với lần chính thức, RTM sinh lại, Gitleaks.
- **Lịch chạy**: mỗi bản: thuộc tính → fuzz → NC, seed lại trước mỗi phần.

### 5.1 Quản lý bug: severity và priority

- **Severity**: theo bảng của C-16 (`docs/qa-kit/rules-core.md`); ví dụ của đồ án: Critical = mất, sai tiền; High = 5xx trên dữ liệu hợp lệ của operation chính, lọc trả sai dữ liệu; Medium = 5xx trên dữ liệu biên, tìm kiếm trả thừa; Low = mã trạng thái, schema lệch nhỏ.
- **Priority**: P1 → P3 theo C-16 (ví dụ của đồ án: P1 = vượt đăng nhập, mất dữ liệu, sai tiền giỏ hàng; P2 = lọc, tìm kiếm trả sai dữ liệu khách nhìn thấy nhưng có cách khác, 5xx trên operation khách dùng, kiểu dữ liệu sai của hợp đồng API; P3 = 5xx chỉ gặp khi tự dựng request, lệch đặc tả không ảnh hưởng khách); hệ thống mẫu không có đội sửa nên bug đề xuất `Deferred` kèm quyết định ở HITL #3.

### 5.2 Cỡ mẫu và số lần lặp

- **Kết quả không tất định**: không mong đợi; cùng seed, `-n`, CSDL vừa seed cho cùng chữ ký và số ca; lần nháp so lần chính thức bằng `compare_draft.py`.
- **Số lần lặp của phép đo**: một lần chính thức mỗi phiên bản code; tái hiện bug ≥ 2 lần.
- **Nhãn chập chờn**: không dùng; lỗi 1/N là ứng viên bug (C-49).

## 6. Môi trường và dữ liệu test

- Python 3.12 (`.venv` từ `requirements.lock` có hash), Docker Desktop context `default`, Schemathesis 4.36.5 trong ảnh ghim digest, Hypothesis 6.178.0.
- Dữ liệu: seed của Toolshop (`migrate:fresh --seed` rồi `cache:clear`) trước mỗi phần; thuộc tính chọn dữ liệu theo chỉ số trong danh mục vừa seed.
- Tài khoản: quản trị demo của Toolshop qua `TS_EMAIL`, `TS_PASSWORD` ở dòng lệnh; CI dùng secret cùng tên.
- **Ngân sách**: không giới hạn request trên bộ loopback riêng; khám phá bước 1 khoảng 170 `GET`.

### 6.1 Giới hạn tác động lên hệ thống được test

- **Đích được phép**: `http://127.0.0.1:8091`, `http://127.0.0.1:8092` (`qa-targets.json`); `raw.githubusercontent.com` chỉ để tải đặc tả ghim.
- **Giới hạn**: cổng chỉ `127.0.0.1`, MariaDB không mở cổng, proxy NC-2 chỉ trong mạng compose.
- **Ngân sách**: không áp dụng.
- **Công cụ tự gửi dữ liệu ra ngoài**: không có (Schemathesis chạy không gửi báo cáo ra ngoài).

## 7. Tiêu chí bắt đầu, kết thúc, tạm dừng

**Tiêu chí bắt đầu**

- Requirement có AC dạng `- **AC-n**:`; hai bản healthy, đặc tả khớp SHA-256 và `GET /docs`; lần nháp feature mẫu hợp lệ.
- Câu hỏi blocking đã trả lời ở HITL #1; TC, cấu hình, NC duyệt ở HITL #2 trước lần chính thức.

**Nhóm 1: tiêu chí hoàn tất kiểm thử**: định nghĩa xong của `docs/qa-kit/pipeline-api-fuzzing-schemathesis.md` mục 11 nhóm 1; mọi dòng "Cổng ủy quyền" có ngày xác nhận của chủ đồ án. Trạng thái ghi ở báo cáo hoàn tất.

**Nhóm 2: tiêu chí sẵn sàng phát hành**: không áp dụng như sản phẩm thật (hệ thống mẫu không phát hành); báo cáo vẫn ghi khuyến nghị cho bản with-bugs theo bug đang mở.

**Tiêu chí tạm dừng**: lần chạy `run-error` hay `invalid-env` (dựng lại bộ, chạy lần mới); Docker Desktop không chạy; hết hạn mức token AI (dừng ở điểm có file trung gian).

**Tiêu chí chạy lại**: điều kiện tạm dừng đã hết, bộ dựng lại và seed.

## 8. Lịch và sản phẩm bàn giao

| Đợt / mốc | Hoạt động | Sản phẩm bàn giao |
|---|---|---|
| 2026-12-25, bước 0 → 2 | Dựng bộ, phân tích, thiết kế | `intake.md`, `spec-review.md`, `fuzz-plan.md`, `test-cases.csv`, `fuzz/scope.json` |
| 2026-12-25, bước 3 → 4 | Test, lần nháp, lần chính thức | `tests/`, `run-results/`, `schemathesis-report/`, `triage.md` |
| 2026-12-25, bước 6 → 9 | Bug, RTM, review cuối, báo cáo | `defects.md`, `rtm.md`, `diff-versions.md`, `docs/bao-cao-hoan-tat.md` |
| 2026-12-25 (hạn 2027-01-08) | Chủ đồ án xác nhận cổng ủy quyền, duyệt kế hoạch, câu trả lời oracle: xong 2026-12-25 | bảng "Cổng ủy quyền" có ngày xác nhận |

## 9. Vai trò và trách nhiệm (RACI rút gọn)

| Việc | Chủ đồ án | orchestrator | Agent theo bước | qa-reviewer | project-manager |
|---|---|---|---|---|---|
| Phạm vi, đích (HITL #0) | A | R (ủy quyền) | – | C | C |
| Câu hỏi, thuộc tính (HITL #1) | A | R (ủy quyền, vai PM) | R (test-design) | C | I |
| TC, cấu hình, NC (HITL #2) | A | R (ủy quyền, vai QA lead) | R (test-impl) | C | I |
| Lần chính thức, triage | I | A | R (executor-schemathesis) | C | I |
| Bug, severity (HITL #3) | A | R (ủy quyền) | R (bug-reporter) | C | I |
| Commit, push | A | R (commit cục bộ) | – | C | I |

- PO, dev: không có (hệ thống mẫu); vai PM do chủ đồ án, ủy quyền cho orchestrator.

## 10. Giao tiếp và điểm duyệt (HITL)

| Điểm duyệt | Sau bước | Người duyệt nhận | Người quyết | Đầu ra |
|---|---|---|---|---|
| HITL #0 | `[0a]` | `intake.md` | orchestrator (ủy quyền) | phạm vi, đích, bản ghim |
| HITL #1 | `[1]` | `q-and-a.md`, `spec-review.md`, `fuzz-plan.md` mục 1 → 3 | orchestrator (ủy quyền, vai PM) | câu trả lời, thuộc tính |
| HITL #2 | `[2]` | `test-cases.csv`, `fuzz-plan.md`, `fuzz/scope.json` | orchestrator (ủy quyền, vai QA lead) | TC `approved`, cấu hình |
| HITL #3 | `[4]` | `triage.md` | orchestrator (ủy quyền) | bug, severity, `spec-drift`, `noise` |

- Agent chỉ trao đổi qua file; chỉ orchestrator gọi agent.
- Quyết định của feature ghi vào `q-and-a.md`, `triage.md`; quyết định cấp dự án và sai sót của AI ghi vào `docs/ai-log.md`.
- Commit chỉ cục bộ; tạo repo công khai và push do chủ đồ án quyết.
- Cổng ủy quyền: cả bốn cổng của feature, ghi ở bảng "Cổng ủy quyền" của `q-and-a.md`; project-manager soát quyết định ủy quyền trước lần chính thức (`reviews/pm/20261225-kickoff.md`).

## 11. Rủi ro dự án và cách xử lý

| Rủi ro | Cách xử lý |
|---|---|
| Quyết định thay người qua cổng ủy quyền chưa được chủ đồ án xác nhận | Mỗi quyết định ghi lý do; review khởi động của project-manager; hạn xác nhận 2027-01-08. Đã đóng: chủ đồ án xác nhận bốn cổng 2026-12-25 |
| Token lọt vào báo cáo công bố (trang lỗi debug in lại header) | `redact.py` trong `run_tests.py`, CF-9, Gitleaks trước mỗi commit và ở CI |
| Docker Desktop trên Windows lỗi bind mount thư mục sâu | Đồ án ở đường dẫn nông; code chỉ mount gốc đồ án và `test-results/` |
| CI chưa từng chạy trên runner cho topic này | Lần push đầu do chủ đồ án theo dõi; ghi kết quả vào báo cáo |
| Thuộc tính đỏ vì oracle sai | Chạy thuộc tính danh mục cả trên sprint5 làm đối chiếu; tái hiện bằng `curl` |
| Chủ đồ án đảo câu trả lời oracle (Q12, Q16 …) sau lần chính thức | Chấp nhận rủi ro làm lại (sửa oracle qua HITL #1 bổ sung, lần chính thức mới); ghi ở `docs/ai-log.md` (review khởi động PM-1, PM-2). Đã đóng: chủ đồ án xác nhận giữ nguyên câu trả lời 2026-12-25 |
| Công bố nội dung có bản quyền của Toolshop qua báo cáo (trang lỗi debug trong cassette có mã nguồn, dữ liệu seed trong phản hồi) | `tools/strip_debug_pages.py` gỡ trang lỗi debug khỏi cassette công bố; dữ liệu seed trong phản hồi (tên sản phẩm, hãng) được giữ trong cassette công bố theo quyết định của chủ đồ án 2026-12-25 |
| Rủi ro còn lại: ghi danh mục không token chưa được đo (Q17); giỏ hàng chỉ thử trên sprint5 | Ghi giới hạn ở báo cáo hoàn tất; cải tiến cho đợt bảo mật. Chủ đồ án chấp nhận rủi ro còn lại 2026-12-25 |

## 12. Câu hỏi mở và giả định

**Giả định**

- Vai quản trị là đối tượng fuzz (Q1).

**Câu hỏi mở**

| # | Câu hỏi | Ai trả lời | Hạn |
|---|---|---|---|
| 1 | Câu hỏi requirement của feature: `qa-runs/toolshop-catalog-cart/q-and-a.md` | orchestrator (vai PM, ủy quyền) | HITL #1 |

## Ghi chú

- Tài liệu này là kế hoạch kiểm thử; tổng quan đồ án ở `README.md`.
- **Thời điểm viết**: trước khi test (sau khám phá chỉ đọc của bước 1).

## Phụ lục: biên bản họp khởi động

Phiên làm việc tương đương họp khởi động, 2026-12-25; chủ trì: orchestrator theo ủy quyền; soát kế hoạch: qa-reviewer (`reviews/review-test-plan.md`).

| Quyết định | Người chốt | Ngày |
|---|---|---|
| Một feature `toolshop-catalog-cart`, phạm vi "tách hai bản" | chủ đồ án (lời giao việc) | 2026-12-25 |
| Bốn cổng HITL ủy quyền cho orchestrator, hạn xác nhận 2027-01-08 | chủ đồ án (lời giao việc) | 2026-12-25 |
| Gỡ feature mẫu `example` sau smoke của bước 0 | orchestrator | 2026-12-25 |
| Xác nhận bốn cổng ủy quyền, duyệt kế hoạch bản 1.1, giữ dữ liệu mẫu trong cassette công bố, chấp nhận rủi ro còn lại | chủ đồ án | 2026-12-25 |

| Việc cần làm | Người làm | Hạn |
|---|---|---|
| Xác nhận bốn dòng "Cổng ủy quyền" (xong 2026-12-25) | chủ đồ án | 2027-01-08 |
| Tạo repo công khai, đặt secret `TS_EMAIL`, `TS_PASSWORD`, push, theo dõi CI | chủ đồ án | sau khi duyệt commit |

## Lịch sử thay đổi

| Ngày | Phiên bản | Thay đổi | Lý do |
|---|---|---|---|
| 2026-12-25 | 1.0 | Bản đầu | Mở đồ án |
| 2026-12-25 | 1.1 | Mục 5.1: ví dụ priority theo đúng tiêu chí P1 của C-16 (tiền, bảo mật, mất dữ liệu, chặn luồng); lọc, tìm kiếm sai có cách khác là P2 | Review bước 6 + 7 D-01: ví dụ P1 cũ trái bảng P1 của C-16 |
| 2026-12-25 | 1.1 | Trạng thái: đã duyệt; mục 8, 11 và phụ lục ghi xác nhận của chủ đồ án | Chủ đồ án duyệt bản 1.1 và xác nhận bốn cổng ủy quyền |
