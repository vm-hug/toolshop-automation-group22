# Toolshop Automation · Nhóm 22

Bộ kiểm thử cuối kỳ sử dụng Python 3.12, Pytest, Playwright và pytest-bdd.
Page Object nằm trong `pages/`, fixture trong `conftest.py`, dữ liệu tham số
trong `data/`. Báo cáo lỗi xem tại [BUG_REPORT.md](docs/BUG_REPORT.md).

## Phân công

| Tài khoản GitHub | Phần việc thể hiện trong lịch sử |
| --- | --- |
| `vm-hug` | Khung Page Object, smoke, API, BDD, CI và regression của các Sprint. |
| `hung220405` | Merge PR #2 và review PR #4. Cần bổ sung commit nội dung đứng tên theo phần việc cuối kỳ. |

Nhóm điền tên sinh viên và cập nhật phần phụ trách theo commit thực tế trước khi nộp.

## Cài đặt và chạy

Trên macOS/Linux, ưu tiên Python 3.12:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m playwright install chromium firefox webkit
test -f .env || cp .env.example .env
```

Trên Windows PowerShell:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m playwright install chromium firefox webkit
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
```

Đặt `BASE_URL`, `API_URL`, `ROUTE_PREFIX` trong `.env` theo phần PROD
của `.env.example`. Biến đã export ở terminal sẽ được ưu tiên.

```bash
python -m pytest -n 2
python -m pytest -m smoke
python -m pytest tests/bdd -v
```

Mở terminal riêng cho BUGGY. Đặt biến môi trường cho cùng bộ test
(macOS/Linux dùng `export`, PowerShell dùng `$env:TEN_BIEN = 'giá trị'`):

| Biến | Giá trị BUGGY |
| --- | --- |
| `BASE_URL` | `https://with-bugs.practicesoftwaretesting.com` |
| `API_URL` | `https://api-with-bugs.practicesoftwaretesting.com` |
| `ROUTE_PREFIX` | `/#` |

```bash
python -m pytest -n 2 --tracing retain-on-failure --screenshot only-on-failure --html=report-buggy.html --self-contained-html
```

Fixture tạo tài khoản riêng qua API cho các ca cần đăng nhập.
Các ca kiểm giỏ khách có context hoặc giỏ mới. Xem [báo cáo lỗi](docs/BUG_REPORT.md)
để phân biệt lỗi sản phẩm và khác biệt giữa PROD và BUGGY.

## GitHub Actions

![CI](https://github.com/vm-hug/toolshop-automation-group22/actions/workflows/ci.yml/badge.svg)

CI dựng Toolshop bằng Docker và chạy toàn suite trên Chromium, Firefox và WebKit.
Ma trận dùng `fail-fast: false` để giữ kết quả đủ ba trình duyệt.
Job PROD dùng `-n 2 --reruns 1` để giới hạn tải và chạy lại một lần
khi lỗi chập chờn. Job BUGGY dùng `-n 2` và chạy mỗi ca một lần, lưu HTML và trace ngay cả khi
phát hiện lỗi. Trên máy cá nhân, có thể chỉnh số worker theo tài nguyên máy.

**Mốc Sprint 3 trên main:** [CI #5](https://github.com/vm-hug/toolshop-automation-group22/actions/runs/46933707399).
Khi mở PR cuối kỳ, chờ cả ba job PROD xanh và lưu link của lượt chạy mới.

![Lượt CI xanh trên main sau Sprint 3](docs/screenshots/ci-green.png)

![Trace Viewer của ca lỗi thành tiền giỏ hàng](docs/screenshots/trace-viewer.png)

## Bảng test case

| ID | Chức năng | Mô tả | Bước chính | Dữ liệu | Kết quả mong đợi |
| --- | --- | --- | --- | --- | --- |
| UI01 | Liên hệ | Kiểm điểm lỗi Subject | Gửi form không chọn chủ đề | Subject trống | Hiện chính xác lỗi Subject |
| UI02 | Tìm kiếm | Tìm hàng có kết quả | Nhập và gửi truy vấn | pliers | Lưới có kết quả, tên chứa pliers |
| UI03 | Chi tiết | Thêm nhiều sản phẩm | Mở chi tiết, nhập số lượng, thêm giỏ | Claw Hammer × 3 | Toast xác nhận, badge bằng 3 |
| UI04 | Xác thực | Thông tin đăng nhập sai | Điền form rồi bấm Login | Email không tồn tại | Hiện lỗi và ở lại trang đăng nhập |
| UI05 | Liên hệ | Gửi form trống | Mở Contact rồi bấm Send | Các trường trống | Hiện lỗi bắt buộc cho Subject và Message |
| UI06 | Chi tiết | Xác nhận thêm thành công | Mở chi tiết và thêm giỏ | Combination Pliers | Toast đúng thông báo thêm thành công |
| UI07 | Giỏ hàng | Tính thành tiền | Thêm hàng, mở giỏ, đọc giá dòng và tổng | Combination Pliers × 2 | Đơn giá × số lượng bằng giá dòng và tổng giỏ một dòng |
| UI08 | Tìm kiếm | Tìm không có kết quả | Gửi truy vấn không khớp | zzz-no-such-tool | Lưới rỗng và hiện thông báo |
| UI09 | Xác thực | Bỏ trống thông tin | Bấm Login với form trống | Email và mật khẩu trống | Hiện lỗi riêng của hai trường |
| UI10 | Điều hướng | Nhãn điều hướng | Mở trang chủ và đọc nhãn | Giao diện tiếng Anh | Đúng chữ Contact và Search |
| UI11 | Danh mục | Phân trang | So metadata API và lưới UI | Trang đầu | Có nút Next nếu còn trang |
| UI12 | Bộ lọc | Giới hạn giá | Nhấn PageDown 4 lần | Giá tối đa 20 | Lưới khớp phản hồi và mọi giá không quá 20 |
| UI13 | Liên hệ | Tệp không rỗng | Điền form hợp lệ, đính kèm tệp rồi bấm Send | Chủ đề Webmaster, tệp TXT có nội dung | Chỉ hiện File should be empty |
| UI14 | Điều hướng | Mở tab mới | Bấm link GitHub ở footer | Liên kết repository Toolshop | Đúng URL ở tab mới, tab gốc giữ nguyên |
| UI15 | Chi tiết | Mở một sản phẩm | Bấm sản phẩm trong lưới | Claw Hammer | Tiêu đề khớp và đơn giá dương |
| UI16 | Tài khoản | Tái sử dụng phiên đăng nhập | Mở Account từ context mới | Storage state của tài khoản test | Tiêu đề My account và menu hiện QA Bot |
| UI17 | Bộ lọc | Lọc theo danh mục | Chọn Hammer rồi đọc lưới | Hammer | Mọi sản phẩm hiển thị đều là búa |
| UI18 | Sắp xếp | Sắp xếp giá tăng | Chọn giá tăng và đọc lưới | price,asc | Giá không giảm |
| UI19 | Sắp xếp | Sắp xếp giá giảm | Chọn giá giảm và đọc lưới | price,desc | Giá không tăng |
| UI20 | Giỏ hàng | Quay lại mua tiếp | Thêm hàng, mở giỏ rồi bấm Continue Shopping | Hammer × 1 | Trở về trang chủ và thấy danh mục |
| NET01 | Mạng | Chặn ảnh | Chặn request ảnh rồi mở trang chủ | Các định dạng ảnh | Request bị chặn, danh sách vẫn hiện |
| NET02 | Mạng | Giả lập danh mục rỗng | Intercept API rồi mở trang chủ | HTTP 200, data rỗng | Hiện thông báo và lưới rỗng |
| NET03 | Mạng | Giả lập API hỏng | Intercept API rồi mở Contact | HTTP 500 | Danh mục rỗng và Contact vẫn dùng được |
| API01 | Giỏ hàng | Lưu số lượng | Tạo giỏ, POST hàng rồi GET giỏ | Sản phẩm động × 2 | Chỉ có một dòng đúng mã và số lượng |
| API02 | Danh mục | Cấu trúc JSON | GET trang đầu | page=1 | HTTP 200, đúng trường và kiểu dữ liệu |
| API03 | Tìm kiếm | Từ khóa từ JSON | GET tìm sản phẩm | pliers | Tên kết quả khớp pliers |
| API04 | Tìm kiếm | Từ khóa từ JSON | GET tìm sản phẩm | hammer | Tên kết quả khớp hammer |
| API05 | Tìm kiếm | Từ khóa từ JSON | GET tìm sản phẩm | saw | Tên kết quả khớp saw |
| API06 | Tìm kiếm | Từ khóa từ JSON | GET tìm sản phẩm | wrench | Tên kết quả khớp wrench |
| API07 | Xác thực | Thiếu token | GET hồ sơ | Không có Authorization | HTTP 401 |
| API08 | Danh mục | Không tìm thấy tài nguyên | GET chi tiết | ID không tồn tại | HTTP 404 |
| API09 | Xác thực | Thiếu dữ liệu đăng ký | POST đăng ký | JSON rỗng | HTTP 422 và lỗi email, password |
| API10 | Tài khoản | Hồ sơ có token | GET hồ sơ bằng bearer token | Tài khoản do fixture tạo | HTTP 200 và đúng email |
| API11 | Xác thực | Cấp token | POST đăng nhập | Thông tin tài khoản do fixture tạo | HTTP 200, bearer token không rỗng |
| API12 | Tìm kiếm | Hồi quy tìm kiếm cờ lê | GET tìm kiếm và đọc toàn bộ tên | wrench | Có kết quả, mọi tên chứa wrench |
| BDD01 | Mua hàng | Thêm kìm và kiểm tiền | Tìm, mở chi tiết, thêm giỏ, kiểm giá | Combination Pliers × 2 | Đúng hàng, tiền dòng và tổng |
| BDD02 | Mua hàng | Thêm búa và kiểm tiền | Tìm, mở chi tiết, thêm giỏ, kiểm giá | Claw Hammer × 3 | Đúng hàng, tiền dòng và tổng |

## Sử dụng AI

| Phần | AI hỗ trợ | Đối chiếu, chỉnh sửa và xác nhận |
|---|---|---|
| Contact thiếu Subject | Đề xuất test dựa trên lỗi của biểu mẫu | Kiểm Subject trống và đúng thông báo tại locator đã xác minh `subject-error` |
| Phủ UI còn thiếu | Đề xuất test thanh trượt, tệp đính kèm và tab mới | Đối chiếu DOM và thông báo thực tế. Test tab cô lập phản hồi từ GitHub nhưng vẫn kiểm đích popup |
| CI BUGGY và báo cáo | Soạn job Docker và mẫu báo cáo | Dùng kết quả chạy thực tế của repo nhóm. Các ca trùng hiện tượng và khác biệt môi trường được phân loại riêng |
| Hoàn thiện cuối kỳ | Codex hỗ trợ bổ sung ca danh mục, sắp xếp, giỏ hàng, route 500, token và cập nhật báo cáo | Đối chiếu đề, Page Object, log pytest và kết quả PROD/BUGGY. Nhóm review phần mình đứng tên trước khi merge. |

Xem [nhật ký kiểm tra](docs/FINAL_VERIFICATION.md) để biết các lệnh và kết quả kiểm tra của đồ án.
