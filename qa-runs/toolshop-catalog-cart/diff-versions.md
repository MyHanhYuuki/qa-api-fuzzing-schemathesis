# So hai bản của feature toolshop-catalog-cart

Chữ ký Schemathesis của with-bugs và sprint5 trên các operation chung, sinh bằng `scripts/diff_versions.py`; bằng chứng phụ, không phải oracle; không sửa tay.

- **Lần chạy**: run-20261225T043259Z (official)
- **Operation chung**: 19
- **Đếm**: chỉ sprint5 5, chỉ with-bugs 3, cả hai 14, không so được 24

| Chữ ký | Bản | Ca nhận ở with-bugs | Ca nhận ở sprint5 |
|---|---|---|---|
| `ST101 GET /categories/search` | cả hai | 15 | 15 |
| `ST101 GET /products` | cả hai | 47 | 25 |
| `ST101 GET /products/{productId}/related` | không so được | 5 | 0 |
| `ST101 POST /brands` | chỉ sprint5 | 12 | 4 |
| `ST101 POST /categories` | chỉ sprint5 | 1 | 1 |
| `ST101 POST /products` | không so được | 0 | 0 |
| `ST101 PUT /brands/{brandId}` | không so được | 4 | 0 |
| `ST101 PUT /categories/{categoryId}` | không so được | 8 | 0 |
| `ST101 PUT /products/{productId}` | không so được | 9 | 0 |
| `ST103 GET /categories/search` | cả hai | 15 | 15 |
| `ST103 GET /products` | cả hai | 47 | 25 |
| `ST103 GET /products/{productId}/related` | không so được | 5 | 0 |
| `ST103 POST /brands` | chỉ sprint5 | 12 | 4 |
| `ST103 POST /categories` | chỉ sprint5 | 1 | 1 |
| `ST103 POST /products` | không so được | 0 | 0 |
| `ST103 PUT /brands/{brandId}` | không so được | 4 | 0 |
| `ST103 PUT /categories/{categoryId}` | không so được | 8 | 0 |
| `ST103 PUT /products/{productId}` | không so được | 9 | 0 |
| `ST108 GET /brands` | chỉ with-bugs | 4 | 2 |
| `ST108 GET /brands/search` | chỉ with-bugs | 13 | 10 |
| `ST108 GET /brands/{brandId}` | chỉ with-bugs | 13 | 19 |
| `ST108 GET /products` | cả hai | 47 | 25 |
| `ST108 GET /products/search` | cả hai | 23 | 13 |
| `ST108 GET /products/{productId}` | chỉ sprint5 | 12 | 8 |
| `ST108 POST /brands` | cả hai | 12 | 4 |
| `ST108 POST /categories` | cả hai | 1 | 1 |
| `ST201 GET /brands/search` | cả hai | 13 | 10 |
| `ST201 GET /categories/search` | cả hai | 15 | 15 |
| `ST201 GET /products` | cả hai | 47 | 25 |
| `ST201 GET /products/search` | cả hai | 23 | 13 |
| `ST201 PUT /brands/{brandId}` | không so được | 4 | 0 |
| `ST201 PUT /categories/{categoryId}` | không so được | 8 | 0 |
| `ST201 PUT /products/{productId}` | không so được | 9 | 0 |
| `ST202 DELETE /brands/{brandId}` | không so được | 5 | 0 |
| `ST202 DELETE /categories/{categoryId}` | không so được | 2 | 0 |
| `ST202 DELETE /products/{productId}` | không so được | 6 | 0 |
| `ST202 POST /brands` | cả hai | 12 | 4 |
| `ST202 POST /categories` | cả hai | 1 | 1 |
| `ST202 POST /products` | không so được | 0 | 0 |
| `ST202 PUT /brands/{brandId}` | không so được | 4 | 0 |
| `ST202 PUT /categories/{categoryId}` | không so được | 8 | 0 |
| `ST202 PUT /products/{productId}` | không so được | 9 | 0 |
| `ST203 DELETE /brands/{brandId}` | không so được | 5 | 0 |
| `ST203 DELETE /products/{productId}` | không so được | 6 | 0 |
| `ST401 DELETE /brands/{brandId}` | không so được | 5 | 0 |
| `ST401 DELETE /products/{productId}` | không so được | 6 | 0 |
