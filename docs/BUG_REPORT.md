# Báo cáo lỗi Toolshop BUGGY · Group 22

Các lỗi được tái hiện ngày 02/12/2026 bằng Chromium, từ suite của nhóm trên nhánh `feature/sprint-3`. Cùng các ca dưới đây đạt khi chạy trên PROD. Ảnh và dữ liệu phản hồi được lấy từ lượt BUGGY của repo nhóm.

```bash
BASE_URL=https://with-bugs.practicesoftwaretesting.com \
API_URL=https://api-with-bugs.practicesoftwaretesting.com ROUTE_PREFIX='/#' \
python -m pytest tests/ui/test_regression.py -v \
  --tracing retain-on-failure --screenshot only-on-failure
```

| Mã | Chức năng | Sai lệch quan sát được | Ca phát hiện |
|---|---|---|---|
| BUG-001 | Thêm vào giỏ | Toast báo thất bại dù sản phẩm đã vào giỏ | B4.a |
| BUG-002 | Giỏ hàng | Thành tiền của dòng sản phẩm hiển thị bằng 0 | B4.b |
| BUG-003 | Xác thực | Đăng nhập trống thiếu phản hồi riêng cho từng trường | B4.d |
| BUG-004 | Điều hướng | Nhãn trang liên hệ viết sai chính tả | B4.e |
| BUG-005 | Tìm kiếm | API trả lại các sản phẩm không liên quan | B4.g |

## BUG-001 — Thêm sản phẩm thành công nhưng toast báo lỗi

1. Mở BUGGY trong phiên trình duyệt mới có giỏ rỗng.
2. Mở **Combination Pliers**, giữ số lượng **1** và bấm **Add to cart**.
3. Xem toast ngay sau khi bấm, đồng thời xem số lượng trên biểu tượng giỏ.

**Mong đợi** Toast hiện `Product added to shopping cart.` sau khi sản phẩm được thêm.

**Thực tế** Toast hiện `Oeps, something went wrong.` dù biểu tượng giỏ tăng lên 1. Ca smoke thêm búa có thể đỏ vì cùng hành vi, nên chỉ tính một lỗi toast.

**Test** `tests/ui/test_regression.py::test_b4_a_add_to_cart_shows_a_toast`.

**Bằng chứng** [Khung hình lấy từ trace lúc toast xuất hiện](screenshots/BUG-001.jpg).

## BUG-002 — Thành tiền dòng sai dù tổng giỏ đúng

1. Mở BUGGY trong phiên có giỏ rỗng và chọn **Combination Pliers**.
2. Nhập số lượng **2**, bấm **Add to cart**, rồi mở giỏ.
3. So sánh đơn giá, số lượng và cột thành tiền.

**Mong đợi** Với đơn giá `$14.15`, hai sản phẩm có thành tiền `$28.30`, bằng tổng của giỏ có một dòng.

**Thực tế** Dòng sản phẩm hiển thị `$00.00`, còn tổng giỏ hiển thị `$28.30`.

**Test** `tests/ui/test_regression.py::test_b4_b_cart_has_a_total`. Các kịch bản BDD đỏ vì cùng sai lệch được gộp vào lỗi này.

**Bằng chứng** [Ảnh giỏ hàng](screenshots/BUG-002.png) · [Trace Viewer](screenshots/trace-viewer.png).

## BUG-003 — Đăng nhập trống chỉ hiện thông báo chung

1. Mở trang đăng nhập của BUGGY.
2. Để trống cả email và mật khẩu, rồi bấm **Login**.
3. Quan sát thông báo dưới biểu mẫu và cạnh từng trường.

**Mong đợi** Trang vẫn ở màn hình đăng nhập, hiển thị `Email is required` và `Password is required`.

**Thực tế** Chỉ hiện `Invalid email or password`, nên người dùng không nhận được hướng dẫn cho trường đang để trống.

**Test** `tests/ui/test_regression.py::test_b4_d_login_empty_form_stays_on_login`.

**Bằng chứng** [Ảnh biểu mẫu trống](screenshots/BUG-003.png).

## BUG-004 — Nhãn Contact viết thành Contakt

1. Mở trang chủ BUGGY với giao diện tiếng Anh.
2. Xem liên kết giữa **Categories** và **Sign in**.

**Mong đợi** Liên kết đến trang liên hệ hiển thị nhãn `Contact`.

**Thực tế** Liên kết đến trang liên hệ hiển thị `Contakt`.

**Test** `tests/ui/test_regression.py::test_b4_e_header_has_contact_and_search`.

**Bằng chứng** [Ảnh thanh điều hướng](screenshots/BUG-004.png).

## BUG-005 — Tìm wrench trả về sản phẩm không liên quan

1. Dùng Swagger của BUGGY hoặc công cụ HTTP gửi `GET /products/search?q=wrench` tới `API_URL`.
2. Mở JSON trả về và đọc tên trong mảng `data`.

**Mong đợi** Phản hồi HTTP 200 chứa các sản phẩm khớp từ khóa tìm kiếm.

**Thực tế** Phản hồi HTTP 200 chứa cả `Phillips Screwdriver` và `Circular Saw`. Hai tên này là ví dụ rõ ràng về sản phẩm không liên quan tới cờ lê.

**Test** `tests/ui/test_regression.py::test_b4_g_search_api_finds_wrench` và ca dữ liệu `wrench` trong `tests/api/test_products_api.py`. Cả hai cùng phát hiện một lỗi.

**Bằng chứng** [Request trong Trace Viewer](screenshots/BUG-005.png) · [Tên sản phẩm trích từ phản hồi trong trace](evidence/BUG-005.json).

## Phân loại các ca đỏ khác

- B4.f kiểm `data-test="pagination-next"` theo phiếu. BUGGY thiếu locator này dù có nút Next page. Không tính vào năm lỗi trên.
- API tạo giỏ `/carts` và việc phục hồi phiên đăng nhập có khác biệt giữa hai môi trường. Không tính lỗi setup và khác biệt cấu hình là lỗi sản phẩm.
- Các ca đỏ còn lại cần xem riêng log và trace trước khi kết luận. Chỉ tính các sai lệch nghiệp vụ có bằng chứng.
