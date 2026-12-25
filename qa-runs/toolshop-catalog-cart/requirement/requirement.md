# Requirement của feature toolshop-catalog-cart

Ticket mô phỏng cho API danh mục sản phẩm và giỏ hàng của Toolshop: hành vi đòi hỏi dùng làm oracle cho fuzz theo đặc tả và cho thuộc tính nghiệp vụ.

- **Feature**: `toolshop-catalog-cart`
- **Hệ thống**: Toolshop `practice-software-testing` release 2.5, bản `sprint5-with-bugs` và `sprint5` (ảnh ghim digest ở `sut/sources.json`)
- **Nguồn**: hệ thống mẫu không có ticket; chủ đồ án (vai PM) viết từ đặc tả OpenAPI và giao diện cửa hàng công khai; chi tiết chốt bằng câu trả lời ở `q-and-a.md`
- **Người duyệt**: orchestrator theo cổng ủy quyền HITL #1 (`q-and-a.md`, bảng "Cổng ủy quyền")

## Bối cảnh

Cửa hàng Toolshop cho khách xem danh mục dụng cụ (lọc theo hãng, loại, khoảng giá; sắp xếp; tìm kiếm; phân trang) và đặt hàng qua giỏ hàng. Quản trị viên thêm, sửa, xoá hãng, loại và sản phẩm qua cùng API. Đợt test này kiểm API, không kiểm giao diện.

## Tiêu chí chấp nhận

- **AC-1**: Mọi operation danh mục (products, brands, categories) với request đúng đặc tả không trả 5xx, chỉ trả mã trạng thái đặc tả khai, thân phản hồi khớp schema của mã đó; request sai đặc tả bị từ chối bằng 4xx.
- **AC-2**: `GET /products?sort=price,asc` trả giá không giảm trong mỗi trang và qua ranh giới hai trang liền nhau, có hay không lọc theo hãng.
- **AC-3**: `GET /products?between=price,<a>,<b>` chỉ trả sản phẩm có giá trong đoạn `[a, b]`, trên mọi trang.
- **AC-4**: Giỏ hàng: thêm sản phẩm đã có trong giỏ thì số lượng cộng dồn, đổi số lượng thì gán, xoá thì bỏ dòng; tổng tiền tính từ giỏ bằng tổng tính từ giá danh mục.
- **AC-5**: Operation quản trị (`DELETE` của products, brands, categories) không có token trả 401.
- **AC-6**: Danh sách sản phẩm phân trang: các trang từ 1 tới `last_page` hợp lại đúng bằng `total` sản phẩm, không sản phẩm nào xuất hiện ở hai trang, với mọi tổ hợp lọc và sắp xếp.
- **AC-7**: `GET /products/search?q=<từ khoá>` chỉ trả sản phẩm có tên khớp từ khoá và không bỏ sót sản phẩm nào có tên khớp; quy tắc khớp chốt ở `q-and-a.md`.
- **AC-8**: Lọc danh sách sản phẩm theo hãng (`by_brand`), loại (`by_category`) hay hình thức thuê (`is_rental`) chỉ trả sản phẩm có đúng thuộc tính đó; danh sách không lọc theo thuê thì không lẫn sản phẩm cho thuê.

## Ngoài phạm vi

- Người dùng, hoá đơn, thanh toán, yêu thích, báo cáo, giao diện web; tải và hiệu năng.
- Giỏ hàng trên `sprint5-with-bugs` (bản này không có `/carts`).
