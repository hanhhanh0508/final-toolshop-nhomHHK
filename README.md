# Toolshop Automation – Đồ án cuối kỳ Nhóm HHK

[![CI](https://github.com/hanhhanh0508/final-toolshop-nhomHHK/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/hanhhanh0508/final-toolshop-nhomHHK/actions/workflows/ci.yml)

Bộ kiểm thử tự động cho ứng dụng Toolshop sử dụng Python, `pytest`, `Playwright` và `pytest-bdd`.

## Bàn giao phần Khôi — đợt fixtures và API

Nhánh `feature/khoi-fixtures-api` đã tích hợp `main` tại `a15fd73` (PR #1, #2,
#3 đã merge), giữ nguyên phần Hạnh/Huyền. Không thay đổi workflow/Docker/settings.
Phần mới của Khôi được gửi qua PR riêng để Huyền review; không push thẳng vào `main`.
Hạnh vẫn dùng nguyên hàm của `ProductPage`/`CartPage` cho BDD.
UI-07→10 được bổ sung ở đợt UI riêng bên dưới; ghi chép đợt API này giữ lại để đối chiếu.

### Bàn giao tiếp: UI-07→10 của Khôi

Nhánh `feature/khoi-product-cart-ui` xuất phát từ `main` sau PR #4 (`839dad2`).
File `tests/ui/test_cart.py` bổ sung bốn test độc lập:

- UI-07: thêm số lượng 3, chờ badge bằng 3 (smoke).
- UI-08: kiểm đúng toast `Product added to shopping cart.`.
- UI-09: hai sản phẩm, số lượng 3 và 2; kiểm từng dòng theo tên, số lượng,
  thành tiền và tổng giỏ bằng tổng hai dòng. Dùng Decimal để tính tiền.
- UI-10: thêm một sản phẩm, **chờ badge 1** trước khi mở giỏ, rồi Continue Shopping.

Tiền điều kiện lấy catalog bằng fixture `api`, chọn hàng còn bán, không phải rental;
hỗ trợ `in_stock` và schema `stock` (nếu có stock thì cần ít nhất 3).
Không hard-code ID, tên sản phẩm, tổng catalog hay URL ứng dụng. Hai sản phẩm
cần nằm ở trang đầu; thiếu dữ liệu thì báo lỗi tiền điều kiện, không skip/xfail.
Mỗi test dùng browser context mới. Không sửa BDD/HomePage của Hạnh hoặc settings
của Huyền. Helper mới của CartPage không thay đổi các hàm BDD đang sử dụng.

Nhật ký AI: commit `79f76d3` lưu nguyên bản **AI draft** do Codex tạo. Đợt rà soát
tiếp theo cũng có Codex hỗ trợ: mở rộng UI-09 từ một sang hai dòng, kiểm theo tên
thay vì thứ tự dòng, tính tiền Decimal và sửa tiền điều kiện theo schema catalog
đã quan sát. Đây không phải xác nhận người thật đã review; Huyền cần review PR.

Chạy riêng sau khi cấu hình biến môi trường:

```bash
python -m pytest tests/ui/test_cart.py --browser chromium -n 2
python -m pytest tests/ui/test_cart.py --browser firefox -n 2
python -m pytest tests/ui/test_cart.py -k continue --browser chromium
```

Đổi **chỉ** BASE_URL/API_URL/ROUTE_PREFIX để chạy BUGGY, giữ nguyên test và assertion.
Report, ảnh và trace nằm trong đường dẫn gitignore; không commit token/storage state.

Kết quả cục bộ ngày 08/12/2026 (đợt UI):

- PROD: `tests checks --browser chromium -n 2`: **53 passed** (39 lượt nghiệp vụ
  trong `tests/`, 14 lượt checks hỗ trợ); không thay assertion của Hạnh/Huyền.
- PROD: bốn UI mới trên Firefox: **4 passed**; UI-10 chạy riêng Chromium:
  **1 passed**, không cần test khác chạy trước.
- BUGGY: cùng bốn UI, Chromium: **1 passed, 3 failed**. UI-08 hiện
  `Oeps, something went wrong.` dù badge đã tăng; UI-09 thành tiền dòng
  `$00.00` thay vì `$42.45`; UI-10 không tìm được button `Continue Shopping`.
  Huyền cần đối chiếu bằng chứng để phân loại UI-10, không mặc định mọi timeout là bug.
- Report: `report-khoi-ui-integration.html`, `report-khoi-ui-prod.html`,
  `report-khoi-ui-buggy.html`; bằng chứng BUGGY: `test-results/khoi-ui-buggy/`.
  Không chạy đồng thời một lượt khác dùng output mặc định `test-results/`, vì nó
  có thể dọn mất output con. WebKit kiểm trên CI do máy cục bộ thiếu `libavif16`.
- Kết quả CI cho commit cuối được ghi ở PR; chưa coi đợt UI đã merge hoặc được duyệt.

### Giao diện dùng chung cho Huyền

| Fixture/helper | Scope | Cách dùng / cam kết |
|---|---|---|
| `api` | session, riêng từng xdist worker | `APIRequestContext` ẩn danh; không đặt Authorization toàn cục. |
| `new_email()`, `strong_password()`, `register_user(api, email, password)` | helper | Email duy nhất; mật khẩu ngẫu nhiên mạnh; thử schema địa chỉ phẳng chỉ khi có lỗi validation địa chỉ. |
| `test_user` | session/worker | `id`, `email`, `password`, `first_name`, `last_name`; không dùng tài khoản chung. |
| `auth_token`, `auth_headers` | session/worker | Truyền `headers=auth_headers` **từng request**. |
| `auth_state` | session/worker | Vẫn trả **đường dẫn chuỗi** tới storage state trong thư mục tạm; không commit. |
| `logged_in_page` | function | Context mới mỗi test, khôi phục cookies/localStorage và sessionStorage đúng origin, có teardown/trace của plugin. |
| `new_cart` | function | Trả ID giỏ mới; sau test chỉ DELETE giỏ do chính fixture vừa tạo. Cleanup lỗi phát cảnh báo, không che assertion gốc. |

`BasePage.nav_menu` giữ nguyên tên, hỗ trợ cả `nav-menu` (PROD) và
`nav-user-menu` (BUGGY). Locator vẫn nằm trong `pages/`, không đổi assertion
để cho BUGGY xanh. `storage_state` không chứa sessionStorage nên fixture khôi phục
phần này bằng init script trước khi app chạy, theo [Playwright](https://playwright.dev/python/docs/auth#session-storage).

### Test case đợt này

| ID | Chức năng / bước thực hiện | Input | Kết quả mong đợi |
|---|---|---|---|
| API-01 | GET trạng thái dịch vụ | `/status` | 200; `app_name == "Toolshop"`; marker smoke. |
| API-02 | GET trang đầu, kiểm từng phần tử | `page=1` | Phân trang đúng kiểu; danh sách không rỗng; id/name/price hợp lệ, không cố định tổng số hoặc ID. |
| API-03 | GET tìm kiếm theo JSON chung | pliers, hammer, saw, wrench | 200; mọi tên khớp từ khóa; 4 lượt parametrize. |
| API-04 | GET tài nguyên khi không có token / không tồn tại | `/users/me`, `/products/does-not-exist` | Lần lượt 401, 404; 2 lượt parametrize. |
| API-09 | Tạo giỏ riêng → chọn sản phẩm → POST → GET → teardown | ID động, quantity=2 | POST 200; đúng một dòng hàng, đúng ID và số lượng; dọn giỏ riêng. |

Chạy sau khi đặt biến môi trường theo `.env.example`:

```bash
python -m pytest tests/api -n 2 -v
python -m pytest checks/test_fixture_contracts.py -v
python -m pytest checks/test_auth_handoff.py -v
```

Phần API của Khôi có **5 nhóm, 9 lượt test**; sau tích hợp Huyền,
`tests/api/` có **9 nhóm, 13 lượt test**. `checks/` chỉ kiểm tra chất lượng fixtures,
không tính thêm vào 17 UI/9 API của bài, không thay thế UI-15/API-05→08 của Huyền;
pytest mặc định chỉ thu thập `tests/`. Kiểm tra contracts mock toàn bộ request;
kiểm tra handoff dùng tài khoản riêng trên môi trường được chọn.

Máy có ROS tự thêm plugin ngoài venv: nếu pytest báo lỗi từ `/opt/ros`, chạy cùng
lệnh với tiền tố `env -u PYTHONPATH -u PYTHONHOME`; không sửa requirements để cài thêm ROS.

### Kết quả cục bộ trước khi tích hợp PR #1 và #3

| Lượt chạy | Kết quả / giới hạn |
|---|---|
| PROD, `pytest tests/api -n 2` | 9 passed. |
| PROD, bản hiệu chỉnh: `pytest tests checks --browser chromium --browser firefox -n 2` | **31 passed**: 13 lượt trong bộ bài (9 API + 2 UI Huyền × 2 browser), 18 lượt kiểm tra nội bộ. Không phải 31 test nghiệp vụ mới. |
| BUGGY, nguyên `tests/`, Chromium, `-n 2`, không rerun | 8 passed, 2 failed, 1 setup error. `wrench` trả cả Angled Spanner/Phillips Screwdriver/Circular Saw; UI-12 thiếu required errors; `/carts` 404 là **khác môi trường**, không tính bug. |
| BUGGY, `checks/test_auth_handoff.py` sau sửa locator | API bearer đúng user, request ẩn danh vẫn 401. Hai context browser đều nhận `/users/me` 200 đúng email, nhưng đều fail nhãn menu: `User Data not found` thay vì `QA Bot`. Cùng một lỗi hiển thị, không tính hai lỗi. Bàn giao Huyền xác nhận trong UI-15. |
| WebKit cục bộ | Chưa chạy được: máy thiếu `libavif16`. Không tự sửa gói hệ thống; Huyền kiểm setup/CI. |
| GitHub CI / Docker tại mốc kiểm tra cũ | Khi đó chưa push/mở PR; Docker daemon cục bộ chưa hoạt động. Không lấy CI xanh của PR #2 làm bằng chứng cho code mới. Kết quả tích hợp mới ghi trong PR của Khôi. |

Report cục bộ (được gitignore): `report-khoi-final-prod.html`,
`report-khoi-buggy.html`, `report-khoi-handoff-buggy.html`.
Ảnh/trace BUGGY: `test-results/khoi-buggy/` và
`test-results/khoi-handoff-buggy-confirmed/`. Huyền cần chọn bằng chứng, ghi vào
`docs/BUG_REPORT.md` ở đợt tổng hợp; chưa coi báo cáo lỗi của nhóm đã hoàn tất.
Không commit state đăng nhập hoặc trace thô có thể chứa token.

### Tích hợp main ngày 08/12/2026

- Đã ghép `main` tại `a15fd73`, giữ nguyên source/test của Hạnh và Huyền.
- Lệnh `pytest tests checks --browser chromium --browser firefox -n 2`:
  **72 passed, 1 failed**. BDD `pliers/2` timeout vì ô quantity bị disabled;
  API site công khai xác nhận sản phẩm đầu tiên `Combination Pliers` có
  `in_stock=false`. Không sửa assertion, không bỏ test, không tính đây là bug
  nghiệp vụ của phần Khôi. BDD cần tiền điều kiện sản phẩm có thể mua.
- Plugin cảnh báo BDD không hỗ trợ chạy nhiều browser trong cùng lượt này;
  kết quả ma trận đầy đủ phải lấy từ từng job CI, mỗi job một browser.
- Report cục bộ: `report-khoi-integration-prod.html`; kết quả CI và review
  cập nhật trong PR của nhánh `feature/khoi-fixtures-api`.

### Nhật ký AI của Khôi

| Phần | Công cụ / bản nháp | Điểm rà soát | Hiệu chỉnh |
|---|---|---|---|
| Fixtures + API | Codex, commit `babf57c` (`AI draft`) | API cart chỉ kiểm `ok`, chưa dọn giỏ; fallback register chỉ đọc lỗi phẳng | Kiểm đúng HTTP 200 theo Swagger, cleanup giỏ riêng trong finally, hỗ trợ lỗi address phẳng/lồng và không retry lỗi khác. |
| Phiên dùng chung | Codex | Cần chứng minh isolation và khôi phục sessionStorage đúng origin; menu BUGGY dùng test id khác | Thêm kiểm tra contracts/handoff, kiểm `/users/me` bằng phiên browser, giữ tên `nav_menu` và thêm test-id dự phòng. |

Việc hiệu chỉnh và chạy kiểm tra ở đợt này vẫn do **Codex hỗ trợ**, không tự nhận là
Khôi đã review thủ công. Khôi cần đọc lại, tự giải thích code và Huyền review PR
trước khi nộp. Commit hiệu chỉnh được lưu riêng sau `AI draft`.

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

## Kết quả CI và phân loại lỗi

- CI sau khi merge PR #2, trên `main` ở commit `06d64b0`: ba job PROD thành công; job BUGGY báo thất bại. [Lượt CI của PR #2 sau merge](https://github.com/hanhhanh0508/final-toolshop-nhomHHK/actions/runs/47837047448)
- Mỗi job tải báo cáo HTML lên artifact riêng. Ở job BUGGY, mở `report-buggy.html` để đối chiếu kết quả với PROD. Ảnh và trace của test giao diện lỗi nằm trong `test-results/` của artifact. Artifact của workflow được lưu 7 ngày.
- [Báo cáo lỗi và bằng chứng](docs/BUG_REPORT.md)

## Sử dụng AI

### Phần của Hạnh

Các commit của PR #1 gồm `c3e54f6` (nháp) và `6d06d3b` (sau rà soát).

| Hạng mục | Bản nháp AI (`AI draft`) | Vấn đề phát hiện khi rà soát | Cách tự chỉnh sửa hoàn chỉnh |
|---|---|---|---|
| `HomePage.set_max_price` & `UI-06` (`pages/home_page.py`, `tests/ui/test_filter.py`) | Dùng CSS `.ngx-slider-pointer-max` và bấm cứng 4 lần `PageDown` không chờ phản hồi mạng. | Sai thứ tự ưu tiên locator và gây race condition đọc giá cũ trước khi API trả kết quả mới. | Đổi sang `get_by_role("slider", name="ngx-slider-max")`, lặp theo `aria-valuenow` kết hợp `expect_response()` cho từng bước và đồng bộ DOM bằng `expect()`. |
| `UI-14` (`tests/ui/test_contact.py`) | Upload tệp `.txt` có nội dung rồi bấm gửi ngay khi các ô bắt buộc đang trống. | Xuất hiện hàng loạt lỗi trường bắt buộc thay vì chỉ 1 lỗi duy nhất `["File should be empty."]`. | Điền hợp lệ các trường `first_name`, `last_name`, `email`, `subject`, `message` (>= 50 ký tự) trước khi đính kèm tệp từ `tmp_path`. |
| `UI-04` (`pages/home_page.py`, `tests/ui/test_search.py`) | Dùng CSS cho nút Next và kiểm tra cứng `count() == 9`, chưa chờ API trang 2. | Dễ gãy khi dữ liệu thay đổi và vi phạm nguyên tắc không phụ thuộc số lượng cố định. | Dùng `get_by_label("Next")`, bọc `expect_response()`, kiểm tra động `pagination_pages.count() > 1` và đối chiếu danh sách sản phẩm trang 2 khác trang 1. |


### Phần của Huyền

| Test | Công cụ | AI viết gì | Điểm cần cải thiện | Thay đổi đã áp dụng | Commit |
|---|---|---|---|---|---|
| UI-12 | ChatGPT | Gửi form trống và kiểm hai thông báo. | Test vẫn có thể qua nếu URL đổi sau khi gửi. | Kiểm thêm URL kết thúc bằng `/auth/login`. | Nháp `eb42290`, sửa `c0e5ec1` trong [PR #2](https://github.com/hanhhanh0508/final-toolshop-nhomHHK/pull/2). |
| UI-15 đến UI-17, API-05 đến API-08 | ChatGPT | Đề xuất 7 test mới, phần bổ sung vào Page Object và bảng ca kiểm thử. | UI-15 lúc đầu chấp nhận tên chỉ khớp một phần. API-07 mới kiểm kiểu và nội dung token khác rỗng. | Bản rà soát so đúng cả tên và dùng chính token vừa cấp để đọc lại hồ sơ. ChatGPT cũng hỗ trợ đề xuất hai thay đổi này. | Nháp API và tài khoản: `21830dc`. Rà soát token và tên tài khoản: `acd2121`. Nháp điều hướng: `d9f0555`. |
