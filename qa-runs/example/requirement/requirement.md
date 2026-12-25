# Requirement của feature example

Yêu cầu mẫu cho bộ test mẫu của code mẫu: hành vi của API danh mục và giỏ hàng Toolshop dùng làm oracle cho fuzz và thuộc tính.

- **Feature**: `example` (test mẫu, xoá khi đồ án có feature thật)
- **Hệ thống**: Toolshop `practice-software-testing` release 2.5, bản `sprint5-with-bugs` và `sprint5` (ảnh ghim digest ở `sut/sources.json`)
- **Nguồn**: viết cho code mẫu từ đặc tả OpenAPI của hai bản và hành vi quan sát được; không do chủ hệ thống viết

## Tiêu chí chấp nhận

- **AC-1**: Mọi operation danh mục (products, brands, categories) với request đúng đặc tả không trả 5xx, chỉ trả mã trạng thái đặc tả khai, thân phản hồi khớp schema của mã đó; request sai đặc tả bị từ chối bằng 4xx.
- **AC-2**: `GET /products?sort=price,asc` trả giá không giảm trong mỗi trang và qua ranh giới hai trang liền nhau, có hay không lọc theo brand.
- **AC-3**: `GET /products?between=price,<a>,<b>` chỉ trả sản phẩm có giá trong đoạn `[a, b]`, trên mọi trang (Q2).
- **AC-4**: Giỏ hàng: thêm sản phẩm đã có thì cộng dồn số lượng, đổi số lượng thì gán, xoá thì bỏ dòng; tổng tiền tính từ giỏ bằng tổng tính từ giá danh mục (Q3, Q4).
- **AC-5**: Operation quản trị (`DELETE` của products, brands, categories) không có token trả 401.
