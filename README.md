# Toolshop Automation – Đồ án cuối kỳ Nhóm HHK

[![CI](https://github.com/hanhhanh0508/final-toolshop-nhomHHK/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/hanhhanh0508/final-toolshop-nhomHHK/actions/workflows/ci.yml)

Bộ kiểm thử tự động cho ứng dụng Toolshop sử dụng Python, `pytest`, `Playwright` và `pytest-bdd`.

## Thành viên nhóm HHK

| Thành viên | Phần phụ trách chính |
|---|---|
| **Lê Thị Đức Hạnh** (@hanhhanh0508) | `pages/home_page.py`, `pages/contact_page.py`, `data/search_keywords.json`, 8 ca UI (`UI-01` → `UI-06`, `UI-13` → `UI-14`), 3 ca giả lập mạng (`NET-01` → `NET-03`), BDD (`shopping.feature` & `test_shopping_bdd.py`), review PR cho Huyền. |
| **Lưu Thị Ánh Huyền** (@LuuThiAnhHuyen) | `pages/login_page.py`, kiểm thử UI xác thực & tài khoản (`UI-11`, `UI-12`, `UI-15` → `UI-17`), API người dùng (`API-05` → `API-08`), cấu hình CI/CD 3 trình duyệt (`chromium`, `firefox`, `webkit`), job `BUGGY`, tổng hợp `docs/BUG_REPORT.md`, review PR cho Khôi. |
| **Khôi** | `pages/base_page.py`, `conftest.py`, fixtures chung, API sản phẩm/giỏ hàng (`API-01` → `API-04`, `API-09`), UI sản phẩm/giỏ hàng (`UI-07` → `UI-10`), review PR cho Hạnh. |

## Cài đặt và chạy

CI dùng Python 3.12. Chạy các lệnh sau ở thư mục gốc repo.

**Windows CMD**

```cmd
if not exist .env copy .env.example .env
if not exist .venv\Scripts\python.exe python -m venv .venv
call .venv\Scripts\activate.bat
python -m pip install -r requirements.txt
python -m playwright install chromium firefox webkit
```

**macOS và Linux**

```bash
test -f .env || cp .env.example .env
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m playwright install chromium firefox webkit
```

**Chạy trên PROD** với cấu hình trong `.env.example`, `ROUTE_PREFIX` trống.

```sh
python -m pytest --collect-only -q
python -m pytest -m smoke
python -m pytest -m api
python -m pytest tests/bdd -v
python -m pytest -n 4
```

**Chạy toàn bộ trên BUGGY** trong một cửa sổ terminal khác, ở thư mục repo. Dùng cùng code và assertion như PROD.

```cmd
set "BASE_URL=https://with-bugs.practicesoftwaretesting.com"
set "API_URL=https://api-with-bugs.practicesoftwaretesting.com"
set "ROUTE_PREFIX=/#"
.venv\Scripts\python -m pytest --browser chromium -n 2 --tracing retain-on-failure --screenshot only-on-failure --html=report-buggy.html --self-contained-html
```

```bash
BASE_URL=https://with-bugs.practicesoftwaretesting.com API_URL=https://api-with-bugs.practicesoftwaretesting.com ROUTE_PREFIX='/#' .venv/bin/python -m pytest --browser chromium -n 2 --tracing retain-on-failure --screenshot only-on-failure --html=report-buggy.html --self-contained-html
```

Trong CI, mỗi job dựng Toolshop từ `toolshop/docker-compose.yml`, nạp seed bằng `toolshop/start.sh` và kiểm thử trên localhost. `push` vào `main`, `pull_request` và `workflow_dispatch` đều kích hoạt CI.

| Nơi chạy | Thiết lập | Lý do |
|---|---|---|
| Máy cá nhân | `-n 4` khi tài nguyên cho phép | Chia việc cho bốn worker. Có thể chạy tuần tự để chẩn đoán một lỗi. |
| CI trên PROD | `-n 2 --reruns 1`, ma trận 3 trình duyệt, `fail-fast: false` | Giới hạn tài nguyên mỗi job, thử lại một lần khi có sự cố tạm thời và giữ kết quả của cả ba trình duyệt. |
| CI trên BUGGY | Chromium, `-n 2`, `continue-on-error: true`, không rerun | Giữ bằng chứng của từng lần thất bại để đối chiếu hành vi. |

## Bảng test case

Bảng mô tả 30 kịch bản theo phân công. Dòng có nhiều bộ dữ liệu sẽ sinh nhiều lượt pytest. Kết quả thực thi gắn với commit và lượt CI trong từng PR.

### Giao diện

| ID | Chức năng | Mô tả | Các bước | Dữ liệu | Kết quả mong đợi | Test đối chiếu |
|---|---|---|---|---|---|---|
| UI-01 | Tìm kiếm | Tìm từ khóa có sản phẩm | Mở trang chủ → nhập từ khóa → tìm → đọc toàn bộ tên. | `data/search_keywords.json` (`pliers`, `hammer`, `saw`, `wrench`) | `search_completed` hiển thị, danh sách > 0 sản phẩm, mọi tên khớp từ khóa. | `test_search_valid_keyword_displays_matching_products` · `tests/ui/test_search.py` |
| UI-02 | Tìm kiếm | Tìm từ khóa không có | Mở trang chủ → tìm từ khóa → đếm thẻ và đọc thông báo. | `"nonexistent_tool_xyz_999"` | Hiển thị 0 thẻ sản phẩm và thông báo `"There are no products found."`. | `test_search_nonexistent_keyword_displays_no_results_message` · `tests/ui/test_search.py` |
| UI-03 | Sắp xếp | Sắp xếp giá hai chiều | Chọn thứ tự → chờ danh sách cập nhật → so cả dãy giá theo chiều đã chọn. | `price,asc`, `price,desc` | Toàn bộ dãy giá trên trang được sắp xếp đúng chiều tăng/giảm dần. | `test_sort_products_by_price_orders_displayed_prices` · `tests/ui/test_search.py` |
| UI-04 | Phân trang | Đọc trang kế tiếp | Ghi danh sách trang 1 → bấm Next → đọc trang hiện hành và danh sách mới. | Danh mục > 1 trang | Bấm `Next` chuyển sang trang `2`, danh sách sản phẩm khác rỗng và khác trang 1 (không hard-code tổng số sản phẩm). | `test_pagination_next_button_loads_second_page_products` · `tests/ui/test_search.py` |
| UI-05 | Bộ lọc | Lọc theo danh mục | Chọn Hammer → chờ kết quả → kiểm tên từng sản phẩm. | Danh mục `Hammer` | Checkbox `Hammer` được chọn, mọi sản phẩm hiển thị đều chứa `"hammer"` (không phân biệt hoa/thường). | `test_filter_hammer_category_displays_only_hammer_products` · `tests/ui/test_filter.py` |
| UI-06 | Bộ lọc | Giới hạn giá bằng thanh trượt | Focus nút phải → hạ về 20 → kiểm aria-valuenow và giá trên lưới. | Thanh trượt giá tối đa về `20` (`PageDown`) | Chờ phản hồi mạng hoàn tất, `aria-valuenow == "20"`, mọi giá sản phẩm hiển thị `<= 20`. | `test_filter_price_slider_max_twenty_displays_products_within_limit` · `tests/ui/test_filter.py` |
| UI-07 | Sản phẩm | Thêm nhiều đơn vị | Mở sản phẩm đang bán → đặt SL 3 → thêm → xem badge. | Giỏ trống, SL 3 | Badge giỏ bằng 3. | `test_cart.py::test_product_add_three_updates_cart_badge` |
| UI-08 | Sản phẩm | Thông báo thêm giỏ | Mở sản phẩm → thêm giỏ → đọc đúng nội dung thông báo. | Sản phẩm có thể mua | `Product added to shopping cart.` | `test_cart.py::test_product_add_displays_success_toast` |
| UI-09 | Giỏ hàng | Tiền theo số lượng | Ghi hai đơn giá → thêm SL 3 và 2 → kiểm từng dòng và tổng. | Đơn giá đọc từ UI, giỏ mới | Tiền dòng = đơn giá × SL; tổng khớp hai dòng. | `test_cart.py::test_cart_multiple_quantity_has_correct_line_and_total` |
| UI-10 | Giỏ hàng | Tiếp tục mua | Thêm 1 → chờ badge 1 → mở giỏ → Continue Shopping. | SL 1 | Trang danh sách mở lại và hiện sản phẩm. | `test_cart.py::test_cart_continue_shopping_returns_product_list` |
| UI-11 | Xác thực | Email chưa đăng ký | Mở Login → nhập email mới và mật khẩu → gửi. | Email ngẫu nhiên | `Invalid email or password` và URL kết thúc bằng `/auth/login`. | `test_login_unknown_email_shows_invalid_credentials` |
| UI-12 | Xác thực | Hai trường bắt buộc | Mở Login → để trống → gửi → kiểm hai lỗi và URL. | Email, mật khẩu trống | `Email is required`, `Password is required`; vẫn ở `/auth/login`. | `test_login_empty_form_shows_required_errors` |
| UI-13 | Liên hệ | Thiếu chủ đề và nội dung | Mở Contact → để trống → Send → đọc lỗi hai trường. | Form Contact để trống | Hiển thị đủ 2 lỗi `"Subject is required"` và `"Message is required"`. | `test_contact_empty_form_displays_required_field_errors` · `tests/ui/test_contact.py` |
| UI-14 | Liên hệ | Quy tắc tệp đính kèm | Nhập đủ thông tin → đính kèm tệp có nội dung → gửi → kiểm danh sách lỗi. | Điền hợp lệ + tệp `.txt` khác rỗng (`tmp_path`) | Chỉ xuất hiện duy nhất 1 lỗi `["File should be empty."]`. | `test_contact_non_empty_attachment_displays_single_file_empty_error` · `tests/ui/test_contact.py` |
| UI-15 | Tài khoản | Dùng lại phiên | Dùng logged_in_page → mở /account → kiểm tiêu đề, menu và URL. | Tài khoản QA Bot do fixture tạo | URL /account, tiêu đề My account, menu đúng tên QA Bot. | `test_account_logged_in_user_sees_own_name` |
| UI-16 | Điều hướng | Chính tả nhãn | Mở trang chủ → đọc link liên hệ và nút tìm. | Trang chủ | Hai nút/link hiển thị, nhãn chính xác Contact và Search. | `test_navigation_header_and_search_show_correct_labels` |
| UI-17 | Điều hướng | Liên kết mở tab mới | Ghi URL gốc → bắt sự kiện mở tab khi bấm link GitHub → kiểm cả hai tab. | Link GitHub ở chân trang | Tab mới đến đúng repo testsmith-io/practice-software-testing trên github.com; tab cũ giữ URL và lưới sản phẩm. | `test_footer_github_link_opens_project_in_new_tab` |

### API

| ID | Chức năng | Mô tả | Các bước | Dữ liệu | Kết quả mong đợi | Test đối chiếu |
|---|---|---|---|---|---|---|
| API-01 | Trạng thái API | Kiểm tên ứng dụng | GET /status → đọc mã và app_name. | GET, không body | 200 và app_name bằng Toolshop. | `test_status_get_returns_toolshop` · `tests/api/test_products_api.py` |
| API-02 | Sản phẩm | Kiểm cấu trúc trang | GET /products trang 1 → đọc dữ liệu phân trang và kiểu trường. | Trang 1 | 200, cấu trúc phân trang và kiểu trường sản phẩm đúng. | `test_products_first_page_returns_pagination_and_product_shape` · `tests/api/test_products_api.py` |
| API-03 | Sản phẩm | Tìm bằng dữ liệu JSON | Đọc JSON → tìm qua API từng từ khóa → đối chiếu tên. | pliers, hammer, saw, wrench | Có kết quả phù hợp cho mỗi ca; mọi tên trả về khớp từ khóa mong đợi. | `test_search_json_keyword_returns_only_matching_products` · `tests/api/test_products_api.py` |
| API-04 | Lỗi API | Hai tình huống 4xx | GET /users/me không token; GET /products/does-not-exist. | Hai dòng parametrize | Lần lượt 401 và 404. | `test_resource_unauthenticated_or_missing_returns_expected_4xx` · `tests/api/test_products_api.py` |
| API-05 | Đăng ký | Trường bắt buộc | POST /users/register → đọc mã và các lỗi theo trường. | {} | 422; email và password đều có danh sách thông báo khác rỗng. | `test_register_empty_body_returns_422_with_field_errors` |
| API-06 | Đăng ký | Kiểm phản hồi tài khoản mới | Gọi register_user → kiểm ID, email, các khóa JSON. | Email mới, mật khẩu mạnh, schema môi trường | 201, có ID, đúng email, không có khóa password. | `test_register_valid_user_omits_password` |
| API-07 | Đăng nhập | Nhận và dùng token vừa cấp | POST /users/login → dùng chính token trả về để GET /users/me. | test_user, mật khẩu riêng | 200, bearer và access_token khác rỗng; token đọc được đúng email. | `test_login_registered_user_receives_bearer_token` |
| API-08 | Hồ sơ | Hồ sơ đúng chủ token | GET /users/me với auth_headers riêng của request → so ID và email. | Bearer của test_user | 200, ID và email trùng với tài khoản của fixture. | `test_users_me_with_token_returns_own_profile` |
| API-09 | Giỏ qua API | Lưu số lượng | Tạo giỏ bằng new_cart → POST sản phẩm SL 2 → GET lại giỏ. | ID sản phẩm thực tế, giỏ mới, SL 2 | Đúng sản phẩm và số lượng 2. | `test_cart_add_quantity_two_persists_matching_product` · `tests/api/test_carts_api.py` |

### Giả lập mạng

| ID | Chức năng | Mô tả | Các bước | Dữ liệu | Kết quả mong đợi | Test đối chiếu |
|---|---|---|---|---|---|---|
| NET-01 | Giả lập mạng | Chặn hình ảnh | Đăng ký route chặn ảnh → mở trang chủ → kiểm request bị chặn và lưới. | `route.abort()` đuôi ảnh | Ít nhất 1 request ảnh bị chặn, danh sách sản phẩm vẫn hiển thị bình thường. | `test_network_abort_image_requests_keeps_product_list_visible` · `tests/ui/test_network.py` |
| NET-02 | Giả lập mạng | Danh sách rỗng | Giả lập phản hồi rỗng → mở trang → kiểm số thẻ và thông báo. | Mock `/products` trả `data: []` | Hiển thị 0 sản phẩm và thông báo `"There are no products found."`. | `test_network_mock_empty_products_displays_no_results` · `tests/ui/test_network.py` |
| NET-03 | Giả lập mạng | API trả lỗi máy chủ | Giả lập 500 → mở trang → kiểm lưới, nhập từ khóa vào ô tìm. | Mock `/products` trả HTTP `500` | Hiển thị 0 sản phẩm, ô tìm kiếm vẫn nhập liệu và tương tác bình thường. | `test_network_mock_products_http_500_keeps_search_usable` · `tests/ui/test_network.py` |

### BDD

| ID | Chức năng | Mô tả | Các bước | Dữ liệu | Kết quả mong đợi | Test đối chiếu |
|---|---|---|---|---|---|---|
| BDD | Mua sắm | Tìm hàng và tính tổng giỏ | Tìm → chọn sản phẩm → ghi đơn giá → thêm số lượng → mở giỏ và so tổng. | `pliers` (SL `2`), `hammer` (SL `3`) | Tìm sản phẩm, thêm đúng số lượng vào giỏ và xác nhận tổng tiền khớp `đơn giá × số lượng`. | `test_bdd_search_and_add_multiple_items_updates_cart_total` · `tests/bdd/test_shopping_bdd.py` |

## Kết quả CI, Trace Viewer và báo cáo lỗi BUGGY

- **Lượt chạy CI tích hợp toàn bộ 30 kịch bản (39 lượt pytest) trên nhánh `main`:** [GitHub Actions Run #15 (`b484a44`)](https://github.com/hanhhanh0508/final-toolshop-nhomHHK/actions/runs/48575377710).
  - **Trên PROD:** Cả 3 trình duyệt **`test (chromium)`**, **`test (firefox)`**, **`test (webkit)`** đều đạt **39 passed, 0 failed**.
  - **Trên BUGGY (`regression on BUGGY`):** Chạy nguyên bộ kiểm thử không chỉnh sửa assertion đạt **24 passed, 14 failed, 1 error** → nhóm đã đối chiếu và xác minh được **10 lỗi thật độc lập** (`BUG-01` → `BUG-10`), gộp 2 ca trùng nguyên nhân và phân loại riêng 3 ca khác biệt môi trường/phiên bản giao diện trong **[Báo cáo lỗi chi tiết `docs/BUG_REPORT.md`](docs/BUG_REPORT.md)**.

### Minh chứng CI xanh 3 trình duyệt trên `main`

![Kết quả CI xanh đủ 3 trình duyệt Chromium, Firefox và WebKit trên nhánh main](docs/screenshots/ci-green.png)

### Minh chứng gỡ lỗi bằng Playwright Trace Viewer

Ảnh dưới đây mở trực tiếp tệp `trace-1.zip` từ gói artifact `report-buggy` của ca `UI-09` (`test_cart_multiple_quantity_has_correct_line_and_total`) bằng lệnh `playwright show-trace`: khung bên trái định vị chính xác bước `Expect "to_have_text"` bị lỗi sau 15 giây, khung DOM ở giữa tô sáng ô thành tiền dòng sản phẩm đang hiển thị sai **`$00.00`**, và khung `Call` bên dưới hiển thị rõ giá trị mong đợi **`$42.45`** (`$14.15 × 3`):

![Playwright Trace Viewer phân tích vết thực thi của lỗi BUG-04 trên môi trường BUGGY](docs/screenshots/trace-viewer.png)

## Sử dụng AI

### Phần của Hạnh

Các commit của PR #1 gồm `c3e54f6` (nháp do **ChatGPT** sinh) và `6d06d3b` (sau khi tự rà soát, hiệu chỉnh).

| Hạng mục | Công cụ | Bản nháp AI (`AI draft`) | Vấn đề phát hiện khi rà soát | Cách tự chỉnh sửa hoàn chỉnh |
|---|---|---|---|---|
| `HomePage.set_max_price` & `UI-06` (`pages/home_page.py`, `tests/ui/test_filter.py`) | ChatGPT | Dùng CSS `.ngx-slider-pointer-max` và bấm cứng 4 lần `PageDown` không chờ phản hồi mạng. | Sai thứ tự ưu tiên locator và gây race condition đọc giá cũ trước khi API trả kết quả mới. | Đổi sang `get_by_role("slider", name="ngx-slider-max")`, lặp theo `aria-valuenow` kết hợp `expect_response()` cho từng bước và đồng bộ DOM bằng `expect()`. |
| `UI-14` (`tests/ui/test_contact.py`) | ChatGPT | Upload tệp `.txt` có nội dung rồi bấm gửi ngay khi các ô bắt buộc đang trống. | Xuất hiện hàng loạt lỗi trường bắt buộc thay vì chỉ 1 lỗi duy nhất `["File should be empty."]`. | Điền hợp lệ các trường `first_name`, `last_name`, `email`, `subject`, `message` (>= 50 ký tự) trước khi đính kèm tệp từ `tmp_path`. |
| `UI-04` (`pages/home_page.py`, `tests/ui/test_search.py`) | ChatGPT | Dùng CSS cho nút Next và kiểm tra cứng `count() == 9`, chưa chờ API trang 2. | Dễ gãy khi dữ liệu thay đổi và vi phạm nguyên tắc không phụ thuộc số lượng cố định. | Dùng `get_by_label("Next")`, bọc `expect_response()`, kiểm tra động `pagination_pages.count() > 1` và đối chiếu danh sách sản phẩm trang 2 khác trang 1. |


### Phần của Huyền

| Test | Công cụ | AI viết gì | Điểm cần cải thiện | Thay đổi đã áp dụng | Commit |
|---|---|---|---|---|---|
| UI-12 | ChatGPT | Gửi form trống và kiểm hai thông báo. | Test vẫn có thể qua nếu URL đổi sau khi gửi. | Kiểm thêm URL kết thúc bằng `/auth/login`. | Nháp `eb42290`, sửa `c0e5ec1` trong [PR #2](https://github.com/hanhhanh0508/final-toolshop-nhomHHK/pull/2). |
| UI-15 đến UI-17, API-05 đến API-08 | ChatGPT | Đề xuất 7 test mới, phần bổ sung vào Page Object và bảng ca kiểm thử. | UI-15 lúc đầu chấp nhận tên chỉ khớp một phần. API-07 mới kiểm kiểu và nội dung token khác rỗng. | Bản rà soát so đúng cả tên và dùng chính token vừa cấp để đọc lại hồ sơ. ChatGPT cũng hỗ trợ đề xuất hai thay đổi này. | Nháp API và tài khoản: `21830dc`. Rà soát token và tên tài khoản: `acd2121`. Nháp điều hướng: `d9f0555`. |

### Phần của Khôi

| Hạng mục | Công cụ | Nội dung AI hỗ trợ | Điểm cần cải thiện | Hiệu chỉnh |
|---|---|---|---|---|
| API-09 | Codex | Gợi ý cách kiểm tra response khi thêm sản phẩm vào giỏ hàng. | Chưa kiểm tra đầy đủ HTTP status và cleanup dữ liệu. | Bổ sung assertion HTTP 200 và teardown giỏ hàng. |
| Authentication fixture | Codex | Hỗ trợ xử lý storage state trong Playwright. | Chưa xử lý sessionStorage khi khôi phục phiên. | Bổ sung init script để khôi phục sessionStorage đúng origin. |
| UI-09 | Codex | Gợi ý cách tính và so sánh giá trị giỏ hàng. | Chưa bao quát trường hợp nhiều sản phẩm. | Kiểm tra từng dòng sản phẩm và sử dụng Decimal để tính tiền. |
| UI-10 | Codex | Hỗ trợ xử lý đồng bộ giao diện. | Có thể xảy ra race condition khi mở giỏ hàng. | Bổ sung điều kiện chờ cart badge cập nhật. |

Commit AI draft: `babf57c`, `79f76d3`.
