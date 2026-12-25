# Câu hỏi và trả lời của feature toolshop-catalog-cart

Phiếu câu hỏi duy nhất của feature: mục "Tiếp nhận" trả lời ở HITL #0, mục "Bước 1" ở HITL #1, mục "Sau HITL #1" ở HITL #3.

- **Chốt HITL #1**: ủy quyền cho orchestrator, xem bảng Cổng ủy quyền
- **Tổng hợp**: 17 câu (blocking: Q1, Q2, Q3, Q4, Q9, Q10, Q12, Q14, Q16) · Answered 17 · Open 0; Q12, Q16 (đề xuất trùng hành vi đã quan sát, review E-01) đã được chủ đồ án xác nhận 2026-12-25, giữ nguyên câu trả lời

## Tiếp nhận (HITL #0)

Không có câu hỏi: đích, bản ghim, phạm vi hai bản, tài khoản, seed và `-n` đã có trong lời giao việc và phiếu môi trường (`intake.md` mục 3, 5, 11).

## Bước 1 (HITL #1)

Người trả lời: orchestrator ở vai PM theo cổng ủy quyền HITL #1, 2026-12-25. Mỗi câu trả lời ghi lý do nghiệp vụ; quan sát `O-xx` chỉ là lý do đặt câu hỏi, không là lý do của câu trả lời (C-09, FZ-10).

### Câu hỏi blocking

| # | Câu hỏi | Context | Đề xuất | Trả lời | Trạng thái | Ảnh hưởng tới test |
|---|---|---|---|---|---|---|
| Q1 | Fuzz bằng vai nào: khách hay quản trị? Với khách, operation quản trị chỉ nhận 401 | `intake.md` mục 9; `spec-review.md` mục 1 (`security`) | Quản trị | Quản trị. Lý do: đối tượng của đợt là toàn bộ API danh mục, gồm thao tác ghi của quản trị; vai khách chỉ phủ được operation đọc | Answered | FR-01, FR-02 |
| Q2 | Lọc theo khoảng giá `between=price,a,b` có gồm hai đầu mút không? | AC-3 | Gồm hai đầu mút | Gồm hai đầu mút. Lý do: khách nhập "từ 10 tới 20" hiểu là gồm 10 và 20; đây là cách đọc thông thường của bộ lọc giá | Answered | oracle PR-1 |
| Q3 | Thêm vào giỏ một sản phẩm đã có thì cộng dồn hay gán số lượng? | AC-4 | Cộng dồn; đổi số lượng là gán | Thêm là cộng dồn, đổi số lượng là gán, xoá là bỏ dòng. Lý do: nút "thêm vào giỏ" bấm hai lần nghĩa là muốn thêm; ô số lượng trong giỏ là nơi gán | Answered | mô hình PR-5 |
| Q4 | Tổng tiền giỏ hàng tính thế nào khi API giỏ không trả trường tổng? | AC-4 | Tổng số lượng × `product.price`, làm tròn 2 chữ số, chưa trừ `discount_percentage` | Tổng = Σ số lượng × `product.price` của dòng giỏ, làm tròn 2 chữ số ở tổng, chưa trừ giảm giá; phải bằng tổng tính từ giá danh mục. Lý do: giảm giá áp ở bước hoá đơn, ngoài phạm vi | Answered | bất biến PR-5 |
| Q9 | `is_rental=false` phải trả gì? | O-01 | Chỉ sản phẩm không cho thuê | Chỉ sản phẩm không cho thuê. Lý do: tham số lọc theo nghĩa của giá trị truyền vào | Answered | oracle PR-7a |
| Q10 | Lọc theo hãng hay loại (không kèm `is_rental`) có được lẫn sản phẩm cho thuê, khi danh sách không lọc thì không có? | O-02; AC-8 | Không | Không. Lý do: lọc chỉ thu hẹp danh sách đang xem; cửa hàng tách trang thuê thiết bị, sản phẩm cho thuê chỉ hiện khi khách chọn `is_rental=true` | Answered | oracle PR-7b |
| Q12 | Tìm kiếm sản phẩm khớp từ khoá thế nào? | O-03, O-04, O-13; AC-7 | Quy tắc hai chiều theo tên | Chỉ theo tên, không phân biệt hoa thường. (a) Mọi kết quả phải chứa từ khoá trong tên (chuỗi con; khớp giữa từ như "ham" → Sledgehammer được chấp nhận; khớp chỉ ở mô tả không được). (b) Mọi sản phẩm có một từ trong tên bắt đầu bằng từ khoá phải có trong kết quả. "Từ" là chuỗi liền nhau gồm chữ cái và chữ số; mọi ký tự khác (khoảng trắng, `-`, `.`, `(`) là ranh giới. (b) chỉ đòi với từ khoá có nghĩa: từ 3 ký tự trở lên và không phải từ nối tiếng Anh (with, and, for, the). Lý do: khách cần thấy vì sao sản phẩm hiện ra (từ khoá nằm trong tên); gõ phần đầu của một từ là cách tìm phổ biến nhất nên phải luôn ra; từ 1 – 2 ký tự và từ nối không mang nghĩa sản phẩm nên không đòi đủ. Điểm trùng hành vi đã quan sát ở sprint5 (bỏ từ nối, ranh giới ở `-`): ghi rõ để chủ đồ án xác nhận ưu tiên. Chủ đồ án xác nhận 2026-12-25, giữ nguyên câu trả lời | Answered | oracle PR-6 |
| Q14 | Tham số `page` không khai ở đặc tả with-bugs nhưng API phân trang theo nó: requirement có đòi phân trang theo `page` không, và các trang phải ghép thế nào? | `spec-review.md` mục 1; AC-6 | Có | Có. Danh sách và kết quả tìm kiếm phân trang theo `page` từ 1 tới `last_page`, `last_page` = ⌈`total` / `per_page`⌉, các trang ghép lại đúng `total` phần tử không trùng. Đặc tả with-bugs thiếu `page` là `spec-drift`. Lý do: khách duyệt danh mục theo trang; số trang phải khớp số sản phẩm thì không có trang rỗng hay sản phẩm bị mất | Answered | PR-2, PR-3, PR-6 (đọc mọi trang) |
| Q16 | Tìm kiếm có trả sản phẩm cho thuê không? | O-12; AC-7 | Có | Có: tìm kiếm phủ cả danh mục, gồm sản phẩm cho thuê. Lý do: khách gõ "crane" là đang tìm cần cẩu cho thuê; khác với lọc (Q10), tìm kiếm không có ngữ cảnh "danh sách đang xem". Chủ đồ án xác nhận 2026-12-25, giữ nguyên câu trả lời | Answered | tập kỳ vọng PR-6 |

### Câu hỏi non-blocking

| # | Câu hỏi | Context | Đề xuất | Trả lời | Trạng thái | Ảnh hưởng tới test |
|---|---|---|---|---|---|---|
| Q5 | Method không khai báo (`TRACE`) trả 405 không có header `Allow`: có là lỗi không? | pipeline mục 4 bước 1 (câu có sẵn) | `noise` | Requirement không đòi `Allow`; đề xuất `noise`, một dòng gộp ở triage, không tắt check; quyết định `noise` ghi ở HITL #3 (`triage.md`). Lý do: không ảnh hưởng khách hay quản trị | Answered | triage ST204 |
| Q6 | `POST` với slug trùng trả 409 mà thân khớp nhiều nhánh `oneOf` của đặc tả: lỗi API hay lỗi đặc tả? | pipeline mục 4 bước 1 | `spec-drift` | Từ chối slug trùng bằng 409 là đúng nghiệp vụ (slug là định danh duy nhất); thân khớp nhiều nhánh là lỗi viết đặc tả (`spec-drift`) | Answered | triage ST108 |
| Q7 | Phản hồi có `null` ở trường đặc tả khai số nguyên hay chuỗi: đặc tả thiếu `nullable` hay API sai? | `spec-review.md` mục 1 (`next_page_url` khai `integer`) | Theo AC | Trường không có trong AC (url trang kế, trang trước) mà giá trị `null` có nghĩa (không có trang kế): `spec-drift`. Trường có trong AC (giá, số lượng, id) mà `null`: ứng viên `real-bug` ở HITL #3 | Answered | triage ST108 |
| Q8 | Đặc tả và API lệch về trường bắt buộc (thiếu tham số vẫn 200, thân rỗng bị 422): bên nào đúng? | pipeline mục 4 bước 1 | Theo AC | Xác định theo AC-1 và câu trả lời khác: dữ liệu sai bị từ chối bằng 4xx là đúng; tham số đặc tả khai bắt buộc mà thiếu vẫn trả kết quả hợp lý thì đặc tả khai thừa (`spec-drift`); 5xx luôn là ứng viên bug. Requirement im lặng thì ghi `spec-drift` kèm câu hỏi ở mục "Sau HITL #1", không coi hành vi là chuẩn | Answered | triage ST201, ST202 |
| Q11 | Lọc `by_category=<loại cha>` có gồm sản phẩm của loại con không? | O-05 | Không đòi ở đợt này | Không đòi ở đợt này; ghi cải tiến. Lý do: giao diện cửa hàng chọn loại lá; loại cha không có sản phẩm trực tiếp trong dữ liệu mẫu | Answered | miền đầu vào PR-7b (chỉ loại lá) |
| Q13 | `page` ≤ 0 hay vượt `last_page`: trả gì? | O-06 | Không là thuộc tính | `page` ≤ 0 coi như trang 1, vượt `last_page` trả `data` rỗng; cả hai chấp nhận, không là thuộc tính. Lý do: khách không tạo được các trang này từ giao diện | Answered | PR-3 chỉ dùng trang 1 → `last_page` |
| Q15 | Tham số lọc rỗng (`between=`) hay sai dạng: từ chối bằng 4xx hay bỏ qua? | O-07; AC-1 | 4xx hay bỏ qua | Từ chối 4xx hay bỏ qua đều nhận; 5xx là lỗi (AC-1) | Answered | triage ST101 `GET /products` |
| Q17 | `POST`, `PUT` của brands, categories, products không khai `security`: thêm, sửa danh mục có đòi token quản trị không? | `spec-review.md` mục 1; AC-5 | Có; ngoài khả năng đo của đợt | Có: mọi thao tác ghi danh mục chỉ dành cho quản trị. Đặc tả thiếu `security` là `spec-drift`; Schemathesis chỉ kiểm `ignored_auth` cho operation có khai `security`, nên đợt này không có test cho ghi không token: ghi giới hạn và cải tiến (đợt bảo mật) | Answered | giới hạn của FR-01; `fuzz-plan.md` mục 6 |

## Sau HITL #1

## Cổng ủy quyền

| Cổng | Người được ủy quyền | Phạm vi | Ngày ủy quyền | Hạn xác nhận | Ngày xác nhận của chủ đồ án |
|---|---|---|---|---|---|
| HITL #0 | orchestrator | Đích, ảnh và digest, đặc tả ghim, phạm vi operation hai bản đúng như lời giao việc (`intake.md` mục 5, 12); không mở rộng phạm vi | 2026-12-25 | 2027-01-08 | 2026-12-25 |
| HITL #1 | orchestrator | Trả lời câu hỏi requirement ở vai PM, chốt thuộc tính `PR-n`; mỗi câu trả lời ghi lý do | 2026-12-25 | 2027-01-08 | 2026-12-25 |
| HITL #2 | orchestrator | Duyệt TC, cấu hình fuzz, NC, ngưỡng FG-05; không loại trừ check | 2026-12-25 | 2027-01-08 | 2026-12-25 |
| HITL #3 | orchestrator | Bug, severity theo C-16, câu hỏi `spec-drift`, quyết định `noise`; mỗi quyết định ghi lý do | 2026-12-25 | 2027-01-08 | 2026-12-25 |

- **Xác nhận 2026-12-25**: chủ đồ án xác nhận cả bốn cổng đúng như các quyết định orchestrator đã ghi: câu trả lời Q3, Q4, Q10, Q12, Q16 giữ nguyên, kế hoạch test bản 1.1, 11 bug cùng severity và priority. Không quyết định nào phải đổi, không cần dòng `HITL #1 (bổ sung 1)` hay lần chính thức mới.

## Lịch sử thay đổi

| Ngày | Thay đổi | Lý do |
|---|---|---|
| 2026-12-25 | Tạo phiếu, bảng Cổng ủy quyền bốn cổng | lời giao việc của chủ đồ án ủy quyền cổng cho orchestrator |
| 2026-12-25 | Bước 1: Q1 → Q15; sau review bước 1 thêm Q16, Q17, viết lại Q7, Q8, Q12, Q14; trả lời cả 17 câu (HITL #1 ủy quyền) | `reviews/review-test-design.md` A-01, B-01, B-02, B-03, D-01, D-04 |
| 2026-12-25 | Điền ngày xác nhận của chủ đồ án cho bốn cổng; Q12, Q16 ghi đã xác nhận | chủ đồ án xác nhận bốn cổng ủy quyền |
