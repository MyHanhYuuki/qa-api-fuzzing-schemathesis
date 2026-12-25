# Câu hỏi và trả lời của feature example

Câu hỏi về oracle của bộ test mẫu và câu trả lời của người duyệt; nhãn chốt mở lần chạy chính thức.

- **Feature**: `example`
- **Số câu**: 8
- **Chốt HITL #1**: <ngày, người duyệt>

| # | Câu hỏi | Trả lời |
|---|---|---|
| Q1 | Fuzz bằng vai nào: khách hay admin? Với khách, mọi operation quản trị chỉ nhận 401 | Admin, để operation có `security` nhận được ca 2xx (TC-004) |
| Q2 | Lọc theo khoảng giá `between=price,a,b` tính hai đầu mút không? | Có, hai đầu mút thuộc khoảng (TC-002) |
| Q3 | Thêm vào giỏ một sản phẩm đã có thì cộng dồn hay gán số lượng? | Cộng dồn; đổi số lượng là gán (TC-003) |
| Q4 | Tổng tiền giỏ hàng tính thế nào khi API giỏ không trả trường tổng? | Tổng số lượng × `product.price`, làm tròn 2 chữ số, chưa trừ `discount_percentage` (TC-003) |
| Q5 | Method không khai báo (`TRACE`) trả 405 không có header `Allow`: có là lỗi không? | Không đòi `Allow`; xếp `noise`, một dòng gộp ở triage |
| Q6 | `POST` với slug trùng trả 409 mà thân khớp nhiều nhánh `oneOf` của đặc tả: lỗi API hay lỗi đặc tả? | Lỗi đặc tả (`spec-drift`); hành vi 409 đúng |
| Q7 | Sản phẩm trả `null` ở trường đặc tả khai số nguyên: đặc tả thiếu `nullable` hay API sai? | Đặc tả thiếu `nullable` (`spec-drift`), chờ chủ hệ thống sửa đặc tả |
| Q8 | Đặc tả và API lệch về trường bắt buộc (thiếu `q` vẫn 200, `{}` bị 422, thân rỗng vẫn 200): bên nào đúng? | Hành vi API là nguồn đúng cho đợt này; ghi `spec-drift`, không tính bug |
