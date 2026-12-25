# Bug của feature example

Bug của bộ mẫu rút từ triage của lần chạy FR-01 (sprint5-with-bugs, seed 42, `-n` 50); lệnh tái hiện sinh bằng `scripts/repro.py example <BUG-nn>`.

- **Feature**: `example`
- **Số bug**: 9, cùng TC-004
- **Nguồn**: `triage.md`; id ca là id của cassette Schemathesis

| Bug | Chữ ký đại diện | TC | Trạng thái | AC | Mức độ | Id ca |
|---|---|---|---|---|---|---|
| BUG-01 | `ST101 GET /products` | TC-004 | Mở | AC-1 | Lớn | X0M6j7 |
| BUG-02 | `ST101 GET /categories/search` | TC-004 | Mở | AC-1 | Lớn | FIrPT0 |
| BUG-03 | `ST101 GET /products/{productId}/related` | TC-004 | Mở | AC-1 | Nhỏ | mHIS9K |
| BUG-04 | `ST101 PUT /brands/{brandId}` | TC-004 | Mở | AC-1 | Lớn | Xm8za3 |
| BUG-05 | `ST101 PUT /categories/{categoryId}` | TC-004 | Mở | AC-1 | Lớn | Q2ahgl |
| BUG-06 | `ST101 PUT /products/{productId}` | TC-004 | Mở | AC-1 | Lớn | 2IM5yf |
| BUG-07 | `ST101 Stateful tests` (`GET /brands/search`) | TC-004 | Mở | AC-1 | Lớn | shzWOV |
| BUG-08 | `ST108 GET /brands` | TC-004 | Mở | AC-1 | Lớn | yPapgO |
| BUG-09 | `ST203 DELETE /brands/{brandId}` | TC-004 | Mở | AC-5 | Nghiêm trọng | l2zrzx |
