# Nhật ký kiểm tra đồ án cuối kỳ · Nhóm 22

Kiểm tra ngày 03/12/2026 trên nhánh `feature/final` của repo nhóm.
Python 3.12.16, Pytest 9.2.0, macOS. Mốc GitHub là commit `294a465` trên `main`.
Các bước 1–5 ghi lại lần triển khai trước. Kết quả sau khi khôi phục dữ liệu theo hướng dẫn xem ở bước 6.

## 1. Tạo nhánh và chạy mốc

```bash
git fetch origin main
git switch --no-track -c feature/final origin/main
export BASE_URL=https://practicesoftwaretesting.com
export API_URL=https://api.practicesoftwaretesting.com
export ROUTE_PREFIX=''
.venv/bin/python -m pytest -n 2 -q
```

Kết quả mốc PROD Chromium: **28 passed, 3 failed**. Cả ba ca đỏ ở
bước thêm `Combination Pliers` vì nút Add to cart hoặc ô số lượng bị vô hiệu hóa.
Kiểm tra API tìm kiếm `pliers` cho thấy `Combination Pliers` có `in_stock: false`
trên PROD. `Slip Joint Pliers` có `in_stock: true` trên PROD và `stock: 11` trên
BUGGY lúc kiểm tra. Đổi dữ liệu của các ca giỏ hàng để kiểm đúng hành vi dự kiến.

## 2. Kiểm tra phần bổ sung và quy tắc đề

Các mục bổ sung gồm lọc theo Hammer, hai hướng sắp xếp giá, Continue Shopping,
giả lập HTTP 500 và kiểm token đăng nhập. Đăng nhập lưu `storage_state` qua
`LoginPage`. Đổi tên các ca B4.4 sang hành vi nghiệp vụ và giữ assertion.

```bash
.venv/bin/python -m pytest -n 2 -q tests/ui/test_sprint3_ui.py tests/ui/test_network.py tests/api tests/bdd
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -p no:cacheprovider -p no:rerunfailures --collect-only -q
git diff --check
```

Lượt tập trung trước khi thay mặt hàng: **24 passed, 1 failed**, lỗi còn lại là
ca BDD của mặt hàng hết hàng. Sau khi đổi mặt hàng, thu thập **37 ca**, tương ứng
37 dòng trong README. Kiểm tra tĩnh xác nhận docstring đủ ba ý cho các hàm test,
không thấy URL tuyệt đối hoặc lệnh sleep trong `pages/` và `tests/`, không thấy
`.env`, venv, cache kiểm thử hay báo cáo HTML được track. `git diff --check` sạch.

## 3. Xác nhận PROD sau khi sửa

Giữ biến PROD ở bước 1. Lượt đầu tại máy thiếu executable Firefox và WebKit.
Cài hai trình duyệt vào thư mục tạm rồi chạy lại:

```bash
.venv/bin/python -m pytest -n 2 --output /private/tmp/group22-results-prod -q
PLAYWRIGHT_BROWSERS_PATH=/private/tmp/group22-final-browsers .venv/bin/python -m playwright install firefox webkit
PLAYWRIGHT_BROWSERS_PATH=/private/tmp/group22-final-browsers .venv/bin/python -m pytest -n 2 --browser firefox --output /private/tmp/group22-results-firefox -q
PLAYWRIGHT_BROWSERS_PATH=/private/tmp/group22-final-browsers .venv/bin/python -m pytest -n 2 --browser webkit --output /private/tmp/group22-results-webkit -q
.venv/bin/python -m pytest -q -m smoke --output /private/tmp/group22-results-smoke
.venv/bin/python -m pytest -v tests/bdd --output /private/tmp/group22-results-bdd
```

| Lượt chạy | Kết quả |
| --- | --- |
| Chromium | 37 passed trong 41,72 giây |
| Firefox | 37 passed trong 50,76 giây |
| WebKit | 37 passed trong 49,28 giây |
| Smoke | 4 passed, 33 deselected |
| BDD | 2 passed |

## 4. Chạy nguyên suite trên BUGGY

```bash
export BASE_URL=https://with-bugs.practicesoftwaretesting.com
export API_URL=https://api-with-bugs.practicesoftwaretesting.com
export ROUTE_PREFIX='/#'
.venv/bin/python -m pytest -n 2 --output /private/tmp/group22-results-buggy \
  --tracing retain-on-failure --screenshot only-on-failure \
  --html=/private/tmp/group22-final-buggy.html --self-contained-html -q
```

Kết quả: **16 failed, 20 passed, 1 error**. Cả bảy ca hồi quy B4.4 đều đỏ.
Lỗi setup của API giỏ là HTTP 404 trên BUGGY và được phân loại là khác
môi trường. Các ca BDD và UI cùng đỏ vì tiền dòng sai được tính là một lỗi.
Ảnh và phản hồi API trong trace xác nhận thêm BUG-006: tìm kiếm trả HTTP 200,
danh sách rỗng nhưng giao diện thiếu thông báo. Báo cáo có **6 lỗi ghi riêng**.

Xem [BUG_REPORT.md](BUG_REPORT.md). HTML và trace gốc nằm trong thư mục tạm
ở máy chạy. Chỉ ảnh và JSON trích bằng chứng được lưu trong Git.

## 5. Hồ sơ PR và nghiệm thu

- README có 37 ca, hướng dẫn macOS/Windows, badge CI, ảnh CI trên main sau
  Sprint 3, ảnh Trace Viewer, công bố AI và phần phân công theo lịch sử.
- CI Docker giữ ba job PROD và một job BUGGY. PROD chạy lại tối đa một lần,
  BUGGY chạy mỗi ca một lần. Cả hai luôn tải bằng chứng lên.
- Kết quả ở trên là từ Toolshop công khai. Khi review PR cuối kỳ, đối chiếu
  thêm kết quả Docker CI với đúng commit của PR, điền tên và phần việc của
  từng thành viên, rồi lấy một lượt approve từ người khác trong nhóm.

## 6. Kiểm tra sau khi khôi phục dữ liệu theo hướng dẫn

Dữ liệu hiện tại dùng `Combination Pliers` cho các ca hồi quy giỏ.
BDD dùng `Combination Pliers × 2` và `Claw Hammer × 3` theo mục 7.
Ca Continue Shopping dùng `Hammer` theo mục 3.4.
Tại thời điểm chạy lại, API PROD trả `in_stock: true` cho Combination Pliers.

```bash
export BASE_URL=https://practicesoftwaretesting.com
export API_URL=https://api.practicesoftwaretesting.com
export ROUTE_PREFIX=''
.venv/bin/python -m pytest -n 2 -q --output /private/tmp/group22-guide-final-prod
```

PROD Chromium: **37 passed** trong 39,85 giây.

```bash
export BASE_URL=https://with-bugs.practicesoftwaretesting.com
export API_URL=https://api-with-bugs.practicesoftwaretesting.com
export ROUTE_PREFIX='/#'
.venv/bin/python -m pytest -n 2 -q --output /private/tmp/group22-guide-buggy \
  tests/bdd/test_shopping_cart.py tests/ui/test_regression.py \
  -k 'pliers or success_toast or correct_line_and_order_totals'
```

BUGGY Chromium: **3 failed** như dự kiến. Hai ca thành tiền thấy `0.0`
thay vì `28.30`, ca toast thiếu thông báo thêm thành công.
Firefox, WebKit và CI GitHub chưa chạy lại cho lần chỉnh dữ liệu này.
