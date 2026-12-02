# toolshop-automation-group22

## Test case Sprint 1

| ID   | Chức năng | Các bước                                       | Dữ liệu                               | Kết quả mong đợi                                |
| ---- | --------- | ---------------------------------------------- | ------------------------------------- | ----------------------------------------------- |
| SM01 | Tìm kiếm  | Mở trang chủ, nhập từ khóa, tìm kiếm           | pliers                                | Có kết quả; mọi tên đều chứa pliers             |
| SM02 | Giỏ hàng  | Mở Claw Hammer, đặt số lượng 3, thêm vào giỏ   | Claw Hammer, 3                        | Toast thành công; badge bằng 3                  |
| SM03 | Đăng nhập | Nhập email không tồn tại và mật khẩu, gửi form | nobody-here@example.com, mật khẩu sai | Hiện lỗi; vẫn ở trang đăng nhập                 |
| SM04 | Liên hệ   | Mở Contact, để trống, gửi form                 | Biểu mẫu trống                        | Hiện Subject is required và Message is required |

## AI hỗ trợ

AI hỗ trợ giải thích Page Object Model và đề xuất nội dung smoke test.

## CI

![CI](https://github.com/vm-hug/toolshop-automation-group22/actions/workflows/ci.yml/badge.svg)

Workflow chạy toàn bộ bộ kiểm thử trên Chromium, Firefox và WebKit.
Mỗi trình duyệt lưu báo cáo HTML và bằng chứng của test lỗi.

## BDD

Luồng: tìm kiếm sản phẩm → mở chi tiết → thêm vào giỏ → kiểm tra tiền.

Feature: tests/bdd/features/shopping_cart.feature

Chạy riêng BDD:

```bash
pytest tests/bdd -v

```

## Sprint 3 — Regression trên Toolshop BUGGY

### Cài đặt và chạy

Dùng Python 3.12. Sau khi tạo môi trường ảo, cài dependency và trình duyệt:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m playwright install chromium firefox webkit
test -f .env || cp .env.example .env
```

Chạy PROD với cấu hình mặc định của `.env`:

```bash
unset BASE_URL API_URL ROUTE_PREFIX
python -m pytest -v
python -m pytest -m smoke -v
```

Chạy toàn bộ bộ test trên BUGGY bằng chính các assertion của PROD:

```bash
BASE_URL=https://with-bugs.practicesoftwaretesting.com \
API_URL=https://api-with-bugs.practicesoftwaretesting.com ROUTE_PREFIX='/#' \
python -m pytest -v -n 2 --tracing retain-on-failure \
  --screenshot only-on-failure --html=report-buggy.html --self-contained-html
```

Hai môi trường dùng chung bộ test. `--browser firefox` hoặc `--browser webkit` chọn trình duyệt khác. Báo cáo chi tiết và ảnh lỗi nằm ở [docs/BUG_REPORT.md](docs/BUG_REPORT.md). Báo cáo HTML, trace thô và file môi trường để ngoài Git.

### Phạm vi kiểm thử

Bốn ca smoke được liệt kê ở đầu README. Các ca còn lại được nhóm theo hành vi dưới đây. Mỗi dòng tham số ở các ca data-driven và BDD sinh một ca kiểm thử riêng.

| ID | Chức năng | Bước chính và dữ liệu | Kết quả mong đợi |
|---|---|---|---|
| UI05 | Tài nguyên bị chặn | Chặn ảnh rồi mở trang chủ | Danh sách sản phẩm vẫn hiện |
| UI06 | Danh sách rỗng | Giả lập phản hồi danh mục rỗng | Trang hiển thị thông báo không có sản phẩm |
| UI07 | Xác thực Subject | Gửi form liên hệ khi Subject trống | Hiện chính xác `Subject is required` ở trường Subject |
| UI08 | Thanh trượt giá | Giảm giới hạn tối đa bằng PageDown | Lưới khớp phản hồi mới và giá nằm trong giới hạn |
| UI09 | Tải tệp lên | Đính kèm tệp có nội dung rồi bấm Send | Hiện `File should be empty.` |
| UI10 | Mở tab mới | Bấm liên kết GitHub ở chân trang | Tab mới tới đường dẫn repository Toolshop, trang gốc vẫn mở |
| UI11 | Chi tiết sản phẩm | Mở Claw Hammer từ danh mục | Tiêu đề khớp và đơn giá dương |
| UI12 | Tài khoản | Tạo context từ `storage_state`, mở Account | Vẫn ở Account và thấy liên kết Profile |
| RG-a | Thêm vào giỏ | Thêm 1 Combination Pliers | Toast xác nhận thêm thành công |
| RG-b | Thành tiền | Thêm 2 Combination Pliers, mở giỏ | Thành tiền bằng đơn giá × số lượng, khớp tổng giỏ |
| RG-c | Tìm kiếm rỗng | Tìm `zzz-no-such-tool` | Lưới rỗng, có thông báo không có sản phẩm |
| RG-d | Đăng nhập trống | Gửi form đăng nhập để trống | Ở lại trang đăng nhập, hiện lỗi bắt buộc cho cả hai trường |
| RG-e | Nhãn điều hướng | Mở trang chủ, đọc liên kết và nút tìm | Hiện đúng Contact và Search |
| RG-f | Phân trang | Đọc `total` và `per_page` của trang đầu | Hiện nút trang sau theo locator của bài nếu còn sản phẩm |
| RG-g | Tìm kiếm API | Gọi tìm kiếm bằng từ `wrench` | Có kết quả, tên từng sản phẩm chứa từ khóa |
| API01 | Danh mục | GET trang sản phẩm đầu tiên | HTTP 200, dữ liệu phân trang và trường hợp lệ |
| API02 | Tìm sản phẩm | GET với 4 từ khóa trong `data/search_keywords.json` | Tất cả tên kết quả khớp từ khóa |
| API03 | Lỗi truy cập | GET hồ sơ không token hoặc sản phẩm không tồn tại | HTTP 401 hoặc 404 tương ứng |
| API04 | Đăng ký lỗi | POST dữ liệu đăng ký rỗng | HTTP 422 và lỗi bắt buộc |
| API05 | Hồ sơ có token | Đăng nhập tài khoản test rồi GET hồ sơ | Trả đúng thông tin tài khoản |
| API06 | Giỏ hàng | Tạo giỏ, POST thêm 2 sản phẩm rồi GET giỏ | Giỏ lưu đúng sản phẩm và số lượng |
| BDD01 | Hành trình mua hàng | Tìm Combination Pliers × 1 hoặc Claw Hammer × 3 rồi mở giỏ | Giỏ có đúng sản phẩm, thành tiền và tổng nhất quán |

### Kiểm chứng và bằng chứng

Kết quả trên Toolshop công khai ngày 02/12/2026, Python 3.12, chạy hai worker. Bộ suite thu thập 31 ca, trong đó 20 ca mang marker `ui`.

| Môi trường | Trình duyệt | Kết quả |
|---|---|---|
| PROD | Chromium | `31 passed` |
| PROD | Firefox | `31 passed` |
| PROD | WebKit | `31 passed` |
| BUGGY | Chromium | `16 passed, 14 failed, 1 error` cho toàn suite. Cả 7 ca B4.4 đều đỏ. |

[Ảnh báo cáo PROD chạy trên máy cá nhân](docs/screenshots/prod-local.png). Lượt Docker local trên Mac không qua khâu khởi động do lỗi mô phỏng AMD64. Kết quả GitHub Actions của job mới cần được xác nhận trên PR.

- [Workflow và lịch sử chạy GitHub Actions](https://github.com/vm-hug/toolshop-automation-group22/actions/workflows/ci.yml).
- Job PROD chạy Chromium, Firefox và WebKit. Job bổ sung `BUGGY (chromium)` dựng `sprint5-with-bugs`, chạy toàn bộ suite và lưu artifact `report-buggy`.
- [Ảnh Trace Viewer từ lượt chạy local của nhóm](docs/screenshots/trace-viewer.png) cho thấy ca kiểm tra thành tiền dòng trên BUGGY.
- [Báo cáo 5 lỗi và bằng chứng](docs/BUG_REPORT.md). Ảnh lượt CI Sprint 3 sẽ lấy từ Actions sau khi branch được đẩy lên và workflow chạy xong.

### Sử dụng AI trong Sprint 3

| Phần | AI hỗ trợ | Đối chiếu, chỉnh sửa và xác nhận |
|---|---|---|
| Contact thiếu Subject | Đề xuất test dựa trên lỗi của biểu mẫu | Kiểm Subject trống và đúng thông báo tại locator đã xác minh `subject-error` |
| Phủ UI còn thiếu | Đề xuất test thanh trượt, tệp đính kèm và tab mới | Đối chiếu DOM và thông báo thực tế. Test tab cô lập phản hồi từ GitHub nhưng vẫn kiểm đích popup |
| CI BUGGY và báo cáo | Soạn job Docker và mẫu báo cáo | Dùng kết quả chạy thực tế của repo nhóm. Các ca trùng hiện tượng và khác biệt môi trường được phân loại riêng |

### Phân công và vấn đáp

Lịch sử Git ghi nhận các phần Sprint 1, Sprint 2 và Sprint 2b qua PR #1 đến #3. Nhóm cần xác nhận tên từng thành viên và phần việc tương ứng khi nộp. Có thể đối chiếu bằng `git log --format='%h %an %s'`.

Khi luyện vấn đáp, mỗi thành viên chọn hai đoạn code mình phụ trách và trình bày trong hai phút. Ví dụ, giải thích cách lấy đơn giá trước khi thêm giỏ và vì sao phải kiểm cả thành tiền dòng lẫn tổng giỏ. Với CI, giải thích ba biến môi trường BUGGY, lý do giữ artifact nếu test đỏ và cách mở trace.
