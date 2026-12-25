# Tiếp nhận yêu cầu test: toolshop-catalog-cart

Phiếu tiếp nhận của feature fuzz API danh mục sản phẩm và giỏ hàng của Toolshop, hai bản chạy cục bộ, theo topic `api-fuzzing-schemathesis`.

- **Người yêu cầu**: chủ đồ án, 2026-12-25
- **Topic**: `api-fuzzing-schemathesis` (lý do ở mục 3)
- **Trạng thái**: đã chốt (cổng ủy quyền)
- **Chốt HITL #0**: ủy quyền cho orchestrator, xem bảng Cổng ủy quyền của q-and-a.md

## 1. Yêu cầu

Tóm lược lời giao việc của chủ đồ án (giữ ý, không chép lời):

- Dựng đồ án fuzz API thật từ topic `api-fuzzing-schemathesis`, chạy pipeline `[0a]` → `[9]` cho một feature `toolshop-catalog-cart`.
- Phạm vi đã duyệt theo cách "tách hai bản": triage Schemathesis 20 operation danh mục trên `sprint5-with-bugs`; so hai bản trên 19 operation chung, chỉ là bằng chứng phụ; thuộc tính PR-5 (state machine giỏ hàng) và khảo sát giỏ hàng trên `sprint5`.
- Cổng HITL ghi dạng ủy quyền cho orchestrator, mỗi quyết định kèm lý do; chủ đồ án xác nhận sau.
- Tài khoản là tài khoản demo công khai của Toolshop, chỉ truyền bằng biến môi trường ở dòng lệnh.

## 2. Nguồn đã kiểm kê

| File / link | Loại | Ngày sửa | Liên quan | Mức đọc | Lý do |
|---|---|---|---|---|---|
| `docs/qa-kit/setup-env-api-fuzzing-schemathesis.md` | phiếu môi trường của topic | 2026-12-25 | đích, ảnh, đặc tả, phạm vi, tài khoản | đọc | cột ví dụ là chính hệ thống được test |
| `docs/qa-kit/pipeline-api-fuzzing-schemathesis.md` mục 4, 5, 6 | pipeline | 2026-12-25 | phạm vi hai bản, câu hỏi requirement có sẵn, NC | đọc | luật của bước và cổng |
| `sut/sources.json` | nguồn ghim | 2026-12-25 | URL đặc tả theo commit, SHA-256, digest ảnh | đọc | nguồn kiểm được (FZ-03) |
| [testsmith-io/practice-software-testing](https://github.com/testsmith-io/practice-software-testing) release 2.5 | repo công khai của hệ thống | 2025 | README (tài khoản demo), giấy phép | lướt | hai dòng hệ thống được test; giấy phép "All rights reserved" |
| Đặc tả OpenAPI hai bản (`sprint5-with-bugs/API/storage/api-docs/api-docs.json`, `sprint5/API/…`) @ `9e7736c3` | OpenAPI | 2025 | 57 và 88 operation (Schemathesis đếm, gồm `QUERY`) | đọc (sau HITL #0) | tải bằng `fetch_sources.py`, không commit |

## 3. Tóm tắt

| Ô | Giá trị | Nguồn | Trạng thái |
|---|---|---|---|
| Feature | `toolshop-catalog-cart` | pipeline mục 7 | Xác nhận |
| Topic | `api-fuzzing-schemathesis`; fuzz REST API theo đặc tả OpenAPI và thuộc tính nghiệp vụ, hệ thống chạy cục bộ | lời giao việc | Xác nhận |
| Công cụ | Schemathesis 4.36.5 (ảnh ghim digest), Hypothesis 6.178.0, pytest 9.2.0, httpx 0.29.0, Python 3.12 | `requirements.lock`, `sut/sources.json` | Xác nhận |
| Bản công khai để tham khảo | `testsmith-io/practice-software-testing` release `2.5` = commit `9e7736c3841ec2bbb9a6822c9e6602353b7b9a65`; giấy phép "All rights reserved" (chỉ xem, chạy với mục đích riêng, phi thương mại) | `sut/sources.json` | Xác nhận |
| Môi trường chạy test | Hai bản chạy bằng ảnh Docker ghim digest trên máy test: `http://127.0.0.1:8091` (`sprint5-with-bugs`), `http://127.0.0.1:8092` (`sprint5`); loại test, riêng; khác bản công khai vì giấy phép không cho host và fuzz ghi, xoá dữ liệu | `qa-targets.json` | Xác nhận |
| Tài khoản | Tài khoản quản trị demo trong README của Toolshop (vai admin); biến `TS_EMAIL`, `TS_PASSWORD` | setup-env mục 3 | Xác nhận |

## 4. Nguồn spec

| Spec | Ở đâu | Định dạng, hệ thống | Cách đọc đề xuất | Người dùng đồng ý |
|---|---|---|---|---|
| Đặc tả OpenAPI hai bản | URL raw GitHub theo commit `9e7736c3` (`sut/sources.json`) | JSON, OpenAPI 3.0.0 (with-bugs) và 3.2.0 (sprint5) | `python scripts/fetch_sources.py` vào `sut/downloads/` (không commit) | có, 2026-12-25 (phạm vi đã duyệt) |
| Requirement | Không có (hệ thống mẫu không có ticket) | — | Đồ án viết requirement mô phỏng ở `requirement/requirement.md`, oracle là AC và câu trả lời `Qn` | có, 2026-12-25 |

## 5. Phạm vi

| Trong / ngoài | Mục | Nguồn |
|---|---|---|
| Trong | with-bugs, vai `triage`: 20 operation danh mục chọn bằng `^/(products\|brands\|categories)` (products 7, brands 6, categories 7); mọi chữ ký có dòng triage | lời giao việc; setup-env mục 3 |
| Trong | sprint5, vai `reference`: 19 operation danh mục có ở cả hai bản (bằng chứng phụ cho so hai bản) và 6 operation giỏ hàng chỉ khảo sát | lời giao việc; pipeline mục 4 "Hai bản" |
| Trong | Thuộc tính nghiệp vụ: danh mục trên with-bugs, chạy lại trên sprint5 làm đối chiếu (quyết định ở HITL #2, `fuzz-plan.md` mục 3); PR-5 state machine giỏ hàng trên sprint5 | lời giao việc; `fuzz-plan.md` |
| Trong | Đối chứng âm NC-1 → NC-4 | pipeline mục 4 "Đối chứng âm" |
| Ngoài | Người dùng, hoá đơn, thanh toán, yêu thích, báo cáo, giao diện web | setup-env mục 4 |
| Ngoài | Route ngoài đặc tả (`GET /logs/laravel.log` của with-bugs): ghi ở "Ứng viên bug ngoài phạm vi", không fuzz | pipeline mục 4 bước 1 |
| Ngoài | Hiệu năng, tải; giỏ hàng trên with-bugs (bản này không có `/carts`) | setup-env mục 4 |

## 6. Đích được phép

| Đích (scheme://host:cổng) | Vai trò | Được tác động | Bằng chứng cho phép |
|---|---|---|---|
| `http://127.0.0.1:8091` | đích test, `sprint5-with-bugs` (nginx của project compose `fuzz-with-bugs`) | có (ghi, xoá; seed lại trước mỗi phần) | chủ đồ án, lời giao việc 2026-12-25; bộ chạy riêng trên máy test |
| `http://127.0.0.1:8092` | đích test, `sprint5` (nginx của project compose `fuzz-sprint5`) | có | như trên |
| `raw.githubusercontent.com` | bên thứ ba: chỉ tải đặc tả theo commit ghim | không (chỉ `GET` file ghim) | nguồn ghim của `sut/sources.json` |

- Bí danh loopback: `localhost`, `127.0.0.1`, `::1` cùng cổng là một đích: có (`loopbackAliases` của `qa-targets.json`).
- Ngân sách request khám phá ở bước 1: khoảng 60 request `GET`, chỉ đọc; thực tế khoảng 170 `GET` (đọc trọn mọi trang của danh sách và tìm kiếm trên hai bản), lệch có ghi ở `spec-review.md`, bộ loopback riêng nên không ảnh hưởng ai.
- Giới hạn request của lần chạy chính thức: không giới hạn (đích loopback riêng, CSDL seed lại trước mỗi phần).

## 7. Ghi chú của người yêu cầu

| Mã | Nội dung | Loại | Kiểm ở đâu |
|---|---|---|---|
| RN-01 | Repo đồ án sẽ công khai: không commit mã, đặc tả hay ảnh của Toolshop; báo cáo đã che token | ràng buộc | trước mỗi commit (Gitleaks, grep riêng tư) |
| RN-02 | So hai bản chỉ là bằng chứng phụ, không là oracle | phạm vi | `fuzz-plan.md` mục so hai bản; báo cáo |
| RN-03 | Docker chỉ dùng context `default`, cổng chỉ `127.0.0.1`; gỡ bộ kèm volume ở cuối đợt | ràng buộc | trước mỗi lần chạy; mục 10 của pipeline |

## 8. Xung đột

| Chủ đề | Nguồn 1 (file + mục, ngày) | Nguồn 2 (file + mục, ngày) | Giá trị tạm chọn | Câu hỏi | Blocking |
|---|---|---|---|---|---|
| Không có ở bước tiếp nhận | — | — | — | — | không |

## 9. Giả định, rủi ro sơ bộ

- **Giả định**: vai admin là đối tượng fuzz để operation có `security` nhận được ca 2xx (câu hỏi Q1 ở bước 1).
- **Rủi ro sản phẩm**: bản with-bugs cài sẵn lỗi ở danh mục (sắp xếp, lọc, tìm kiếm, phân trang); thuộc tính đỏ là kết quả mong đợi, không là lỗi testware.
- **Rủi ro dự án**: id của sprint5 là ULID nên operation `/{id}` của bản này gần như chỉ nhận 404 (FG-06); ảnh API with-bugs chỉ chạy được bằng nginx tự cấu hình; đường dẫn đồ án sâu có thể gây lỗi bind mount của Docker Desktop trên Windows.

## 10. Câu hỏi mở

- Không có câu blocking ở bước tiếp nhận; câu hỏi requirement mở ở bước 1 (`q-and-a.md`).

## 11. Nháp setup-env

| Ô của `setup-env-api-fuzzing-schemathesis.md` | Giá trị | Nguồn |
|---|---|---|
| Danh sách đích | `http://127.0.0.1:8091`, `http://127.0.0.1:8092` | mục 6 |
| Phạm vi triage | with-bugs, `^/(products\|brands\|categories)`, 20 operation | mục 5 |
| Phạm vi bản thứ hai | sprint5, 19 operation chung (`reference`) + 6 giỏ hàng (khảo sát) | mục 5 |
| Tài khoản | admin demo; `TS_EMAIL`, `TS_PASSWORD` | mục 3 |
| Seed, `-n` | 42, 50; bốn pha; `--checks all`; `--workers 1` | setup-env mục 3 (chốt ở HITL #2) |

## 12. Mục thêm của topic

```
Hệ thống: testsmith-io/practice-software-testing | 2.5 | 9e7736c3841ec2bbb9a6822c9e6602353b7b9a65 | All rights reserved |
          API with-bugs @sha256:20f0de57…f55dd, API sprint5 @sha256:881cb7ec…553f0, Schemathesis 4.36.5 @sha256:99257264…39ba4
          (digest đủ ở sut/sources.json; nginx, MariaDB ghim ở docker-compose.yml)
Đặc tả: sut/downloads/specs/<bản>.json | URL theo commit 9e7736c3 | SHA-256 ở sut/sources.json | stack.py up so GET /docs
Phạm vi: with-bugs | ^/(products|brands|categories) | 20 operation (danh sách ở fuzz/scope.json) | triage
         sprint5 | include_name | 19 operation chung + 6 giỏ hàng khảo sát | reference
Tài khoản, seed, -n: admin | TS_EMAIL, TS_PASSWORD | 42 | 50
Đích: 127.0.0.1:8091 (with-bugs), 127.0.0.1:8092 (sprint5)
```

## Lịch sử thay đổi

| Ngày | Thay đổi | Lý do |
|---|---|---|
| 2026-12-25 | Tạo phiếu; HITL #0 ủy quyền cho orchestrator | phạm vi đã được chủ đồ án duyệt trong lời giao việc |
| 2026-12-25 | Mục 5: thuộc tính danh mục chạy thêm trên sprint5 làm đối chiếu | review khởi động PM-3; không thêm operation hay đích, chỉ thêm phép đối chiếu |
