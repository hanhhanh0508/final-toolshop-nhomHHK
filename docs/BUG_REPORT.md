# Báo cáo lỗi Toolshop (Môi trường BUGGY) — Nhóm HHK

## 1. Lượt chạy đối chứng và phạm vi kiểm thử

Nhóm chạy **nguyên vẹn cùng một bộ kiểm thử** (không chỉnh sửa mã test hay câu lệnh `assert`/`expect`, chỉ chuyển cấu hình qua biến môi trường `SPRINT=sprint5-with-bugs` và `ROUTE_PREFIX=/#`) để đối chiếu giữa hai môi trường **PROD** và **BUGGY** trên GitHub Actions:

- **Lượt chạy CI tích hợp đầy đủ trên `main`:** [GitHub Actions Run #15 (`b484a44`)](https://github.com/hanhhanh0508/final-toolshop-nhomHHK/actions/runs/48575377710)
- **Môi trường trong CI Docker:** Giao diện `http://localhost:4200/#/` (`sprint5-with-bugs`), REST API `http://localhost:8091`.

| Môi trường / Job CI | Commit | Kết quả thực thi (39 lượt pytest từ 30 kịch bản) | Gói Artifact |
|---|---|---|---|
| **PROD — `test (chromium)`** | `b484a44` | **39 passed, 0 failed** | `report-chromium` |
| **PROD — `test (firefox)`** | `b484a44` | **39 passed, 0 failed** | `report-firefox` |
| **PROD — `test (webkit)`** | `b484a44` | **39 passed, 0 failed** | `report-webkit` |
| **BUGGY — `regression on BUGGY`** | `b484a44` | **24 passed, 14 failed, 1 error** | `report-buggy` (`report-buggy.html` + `test-results/`) |

Từ **15 lượt không đạt** trên BUGGY (`14 failed` + `1 error`), áp dụng đúng quy tắc **Mục 3.13** của đề bài:
- Xác minh được **10 lỗi thật độc lập của hệ thống** (`BUG-01` → `BUG-10`, xanh trên cả 3 trình duyệt PROD, đỏ trên BUGGY, có ảnh chụp màn hình và trace đối chứng).
- **2 lượt đỏ trùng nguyên nhân gốc** được gộp chung vào mã lỗi tương ứng (`BUG-01` và `BUG-09`), không đếm trùng.
- **3 lượt đỏ/error do khác biệt môi trường hoặc khác biệt phiên bản component giao diện** được tách riêng ở Mục 4 (*Không tính vào số lỗi*).

---

## 2. Bảng tổng hợp 10 lỗi thật độc lập đã xác minh

| Mã lỗi | Chức năng | Tiêu đề hành vi lỗi | Mức độ | Test phát hiện (kèm test trùng đã gộp) |
|---|---|---|---|---|
| **BUG-01** | Tìm kiếm sản phẩm (API & UI) | Tìm từ khóa `wrench` trả về lẫn cả tua vít (`Phillips Screwdriver`) và cưa đĩa (`Circular Saw`) | Medium | `tests/api/test_products_api.py::test_search_json_keyword_returns_only_matching_products[wrench]`<br>*(Gộp trùng: `tests/ui/test_search.py::test_search_valid_keyword_displays_matching_products[chromium-wrench]`)* |
| **BUG-02** | Đăng ký tài khoản (`POST /users/register`) | Phản hồi HTTP `201 Created` trả lộ trường `password` của người dùng trong JSON | High | `tests/api/test_users_api.py::test_register_valid_user_omits_password` |
| **BUG-03** | Bộ lọc giá — Thanh trượt (`Price Range`) | Hạ thanh trượt giá tối đa về `20` (`1 - 20`) vẫn hiển thị sản phẩm giá vượt `$20.00` (`Bolt Cutters` `$48.41`) | Medium | `tests/ui/test_filter.py::test_filter_price_slider_max_twenty_displays_products_within_limit[chromium]` |
| **BUG-04** | Giỏ hàng — Tính thành tiền dòng | Cột thành tiền từng dòng sản phẩm (`line-price`) trong giỏ hàng luôn hiển thị `$00.00` | High | `tests/ui/test_cart.py::test_cart_multiple_quantity_has_correct_line_and_total[chromium]` |
| **BUG-05** | Chi tiết sản phẩm — Thêm vào giỏ | Bấm `Add to cart` thành công nhưng bật toast báo lỗi đỏ `"Oeps, something went wrong."` | Medium | `tests/ui/test_cart.py::test_product_add_displays_success_toast[chromium]` |
| **BUG-06** | Đăng nhập — Kiểm tra trường bắt buộc | Gửi form đăng nhập để trống không báo lỗi từng trường mà báo sai `"Invalid email or password"` | Medium | `tests/ui/test_auth.py::test_login_empty_form_shows_required_errors[chromium]` |
| **BUG-07** | Liên hệ (`Contact`) — Chủ đề & Tệp đính kèm | Đã chọn `Customer service` và đính kèm tệp khác rỗng nhưng form báo sai `"Subject is required"` và bỏ qua lỗi tệp | Medium | `tests/ui/test_contact.py::test_contact_non_empty_attachment_displays_single_file_empty_error[chromium]` |
| **BUG-08** | Điều hướng & Nhãn giao diện | Sai chính tả nhiều nhãn giao diện chính: `"Contakt"`, `"Serch"`, `"Sorth"` | Low | `tests/ui/test_navigation.py::test_navigation_header_and_search_show_correct_labels[chromium]` |
| **BUG-09** | Trang chủ — Trạng thái danh sách rỗng | Khi danh sách sản phẩm rỗng, trang chủ không hiển thị thông báo `"There are no products found."` | Low | `tests/ui/test_network.py::test_network_mock_empty_products_displays_no_results[chromium]`<br>*(Gộp trùng: `tests/ui/test_search.py::test_search_nonexistent_keyword_displays_no_results_message[chromium]`)* |
| **BUG-10** | Tài khoản đã đăng nhập (`My account`) | Menu người dùng trên thanh điều hướng hiển thị `"User Data not found"` thay vì tên tài khoản `"QA Bot"` | Medium | `tests/ui/test_account.py::test_account_logged_in_user_sees_own_name[chromium]` |

---

## 3. Chi tiết từng lỗi và bằng chứng

### BUG-01 — Tìm từ khóa `wrench` trả về lẫn tua vít và cưa đĩa

- **Chức năng & Môi trường:** Tìm kiếm sản phẩm (`GET /products/search?q=wrench` và ô tìm kiếm trang chủ `/#/`) · BUGGY (`sprint5-with-bugs`) · Commit `b484a44` ([CI Run #15](https://github.com/hanhhanh0508/final-toolshop-nhomHHK/actions/runs/48575377710)).
- **Các bước tái hiện:**
  1. Gửi yêu cầu `GET /products/search?q=wrench` (hoặc mở trang chủ `/#/`, nhập `wrench` vào ô tìm kiếm và bấm nút tìm).
  2. Đọc danh sách tên sản phẩm trong mảng `data` của JSON phản hồi và các thẻ `product-name` hiển thị trên lưới.
- **Mong đợi:** Chỉ trả về các sản phẩm thuộc nhóm cờ-lê khớp với từ khóa `wrench` (trên PROD trả về `['Adjustable Wrench']`).
- **Thực tế:** Hệ thống trả HTTP `200` với 4 sản phẩm: `['Adjustable Wrench', 'Angled Spanner', 'Phillips Screwdriver', 'Circular Saw']` — lẫn cả tua vít 4 cạnh và máy cưa đĩa hoàn toàn sai chủng loại.
- **Test phát hiện:**
  - `tests/api/test_products_api.py::test_search_json_keyword_returns_only_matching_products[wrench]` (`API-03`)
  - Test trùng nguyên nhân đã gộp: `tests/ui/test_search.py::test_search_valid_keyword_displays_matching_products[chromium-wrench]` (`UI-01`)
- **Bằng chứng:** Artifact `report-buggy`, trace `test-results/tests-api-test-products-api-py-test-search-json-keyword-returns-only-matching-products-wrench/trace.zip` và `test-results/tests-ui-test-search-py-test-search-valid-keyword-displays-matching-products-chromium-wrench/trace.zip`.

![BUG-01: Kết quả tìm kiếm wrench hiển thị cả Phillips Screwdriver và Circular Saw](screenshots/BUG-01-search-wrench.png)

---

### BUG-02 — API đăng ký tài khoản trả lộ trường `password` trong phản hồi HTTP 201

- **Chức năng & Môi trường:** Đăng ký người dùng (`POST /users/register`) · BUGGY API (`http://localhost:8091`) · Commit `b484a44` ([CI Run #15](https://github.com/hanhhanh0508/final-toolshop-nhomHHK/actions/runs/48575377710)).
- **Các bước tái hiện:**
  1. Gửi yêu cầu `POST /users/register` với email mới hợp lệ, mật khẩu mạnh và thông tin địa chỉ đúng định dạng của môi trường.
  2. Kiểm tra mã trạng thái HTTP và danh sách khóa JSON trong body phản hồi.
- **Mong đợi:** Trả về HTTP `201 Created` gồm `id`, `email` và thông tin hồ sơ cơ bản, tuyệt đối không trả lại trường `password`.
- **Thực tế:** Phản hồi HTTP `201` trả về đối tượng JSON có chứa trực tiếp khóa `"password"` (`AssertionError: Registration returned a password field` trong danh sách khóa `['first_name', 'last_name', 'address', 'phone', 'dob', 'password', 'email', ...]`), gây rò rỉ dữ liệu xác thực nhạy cảm.
- **Test phát hiện:** `tests/api/test_users_api.py::test_register_valid_user_omits_password` (`API-06`).
- **Bằng chứng:** Artifact `report-buggy`, trace mạng `test-results/tests-api-test-users-api-py-test-register-valid-user-omits-password/trace.zip` (ảnh dưới trích nguyên danh sách khóa JSON từ `trace.zip`, đã ẩn giá trị).

![BUG-02: Các khóa JSON trả về từ POST /users/register chứa trường password](screenshots/BUG-02-register-password.png)

---

### BUG-03 — Thanh trượt lọc giá tối đa về `20` vẫn hiển thị sản phẩm giá trên `$20.00`

- **Chức năng & Môi trường:** Bộ lọc khoảng giá trang chủ (`Price Range` slider `/#/`) · BUGGY UI · Commit `b484a44` ([CI Run #15](https://github.com/hanhhanh0508/final-toolshop-nhomHHK/actions/runs/48575377710)).
- **Các bước tái hiện:**
  1. Mở trang chủ `/#/`, focus vào nút trượt giá tối đa (`ngx-slider-max`, mặc định `100`).
  2. Nhấn `PageDown` từng bước và chờ phản hồi `/products` hoàn tất cho tới khi `aria-valuenow="20"` (nhãn hiển thị `1 - 20`).
  3. Kiểm tra giá của toàn bộ các thẻ sản phẩm hiển thị trên lưới.
- **Mong đợi:** Mọi sản phẩm hiển thị trên trang đều có đơn giá `<= $20.00` (`0` sản phẩm vượt ngưỡng `$20.00`).
- **Thực tế:** Dù nhãn thanh trượt đã ở mức `1 - 20`, trên lưới sản phẩm vẫn hiển thị 1 sản phẩm có giá vượt quá `$20.00` (`Bolt Cutters` ở cột thứ 3 với giá `$48.41`; `Locator expected to have count '0', Actual value: 1`).
- **Test phát hiện:** `tests/ui/test_filter.py::test_filter_price_slider_max_twenty_displays_products_within_limit[chromium]` (`UI-06`).
- **Bằng chứng:** Artifact `report-buggy`, trace `test-results/tests-ui-test-filter-py-test-filter-price-slider-max-twenty-displays-products-within-limit-chromium/trace.zip`.

![BUG-03: Thanh trượt ở mức 1 - 20 nhưng vẫn hiển thị thẻ sản phẩm Bolt Cutters](screenshots/BUG-03-price-slider.png)

---

### BUG-04 — Thành tiền từng dòng sản phẩm (`line-price`) trong giỏ hàng luôn hiển thị `$00.00`

- **Chức năng & Môi trường:** Giỏ hàng (`/#/checkout`) · BUGGY UI · Commit `b484a44` ([CI Run #15](https://github.com/hanhhanh0508/final-toolshop-nhomHHK/actions/runs/48575377710)).
- **Các bước tái hiện:**
  1. Mở sản phẩm `Combination Pliers` (`$14.15`), đặt số lượng `3` và bấm `Add to cart`.
  2. Quay lại danh mục, mở sản phẩm `Pliers` (`$12.01`), đặt số lượng `2` và bấm `Add to cart`.
  3. Mở trang giỏ hàng `/#/checkout` và kiểm tra cột thành tiền (`data-test="line-price"`) của từng dòng.
- **Mong đợi:** Thành tiền dòng `Combination Pliers` hiển thị `$42.45` (`$14.15 × 3`), dòng `Pliers` hiển thị `$24.02` (`$12.01 × 2`), tổng giỏ hàng `$66.47`.
- **Thực tế:** Tổng cuối bảng tính `$66.47` nhưng cột thành tiền (`line-price`) của cả hai dòng đều hiển thị cứng **`$00.00`** (`Locator expected to have text '$42.45', Actual value: $00.00`; đồng thời tiêu đề cột `Total` bị lặp 2 lần).
- **Test phát hiện:** `tests/ui/test_cart.py::test_cart_multiple_quantity_has_correct_line_and_total[chromium]` (`UI-09`).
- **Bằng chứng:** Artifact `report-buggy`, trace `test-results/tests-ui-test-cart-py-test-cart-multiple-quantity-has-correct-line-and-total-chromium/trace-1.zip` (cũng được mở minh họa trực tiếp trên Playwright Trace Viewer ở `README.md`).

![BUG-04: Cả hai dòng sản phẩm trong giỏ hàng đều hiển thị thành tiền $00.00](screenshots/BUG-04-cart-line-price.png)

---

### BUG-05 — Thêm sản phẩm vào giỏ hàng hiện toast báo lỗi đỏ `"Oeps, something went wrong."`

- **Chức năng & Môi trường:** Chi tiết sản phẩm — Thêm vào giỏ (`/#/product/...`) · BUGGY UI · Commit `b484a44` ([CI Run #15](https://github.com/hanhhanh0508/final-toolshop-nhomHHK/actions/runs/48575377710)).
- **Các bước tái hiện:**
  1. Mở trang chi tiết một sản phẩm còn hàng (`Combination Pliers`, giá `$14.15`).
  2. Để số lượng `1` và bấm nút `Add to cart`.
  3. Quan sát thông báo toast (`role="alert"`) và badge giỏ hàng trên thanh điều hướng.
- **Mong đợi:** Hệ thống hiển thị toast thông báo thành công `"Product added to shopping cart."`.
- **Thực tế:** Dù sản phẩm đã được đưa vào giỏ (badge giỏ hàng góc phải tăng lên `1`), giao diện lại bật toast cảnh báo nền đỏ (`class="toast bg-danger"`) với nội dung **`" Oeps, something went wrong. "`**, gây hiểu nhầm cho người mua.
- **Test phát hiện:** `tests/ui/test_cart.py::test_product_add_displays_success_toast[chromium]` (`UI-08`).
- **Bằng chứng:** Artifact `report-buggy`, trace `test-results/tests-ui-test-cart-py-test-product-add-displays-success-toast-chromium/trace-1.zip`.

![BUG-05: Badge giỏ hàng đã lên 1 nhưng thông báo thành công không xuất hiện đúng](screenshots/BUG-05-add-to-cart-toast.png)

---

### BUG-06 — Gửi form đăng nhập trống báo sai `"Invalid email or password"` thay vì lỗi trường bắt buộc

- **Chức năng & Môi trường:** Xác thực — Đăng nhập (`/#/auth/login`) · BUGGY UI · Commit `b484a44` ([CI Run #15](https://github.com/hanhhanh0508/final-toolshop-nhomHHK/actions/runs/48575377710)).
- **Các bước tái hiện:**
  1. Mở trang đăng nhập `/#/auth/login`.
  2. Để trống cả hai ô `Your E-mail *` và `Your password *`, sau đó bấm nút `Login`.
  3. Kiểm tra thông báo lỗi dưới từng trường (`email-error`, `password-error`).
- **Mong đợi:** Form chặn gửi phía client và hiển thị rõ hai lỗi trường bắt buộc `"Email is required"` và `"Password is required"`.
- **Thực tế:** Phần tử `email-error` không xuất hiện (`Actual value: None`), thay vào đó hệ thống hiển thị hộp lỗi chung **`"Invalid email or password"`**.
- **Test phát hiện:** `tests/ui/test_auth.py::test_login_empty_form_shows_required_errors[chromium]` (`UI-12`).
- **Bằng chứng:** Artifact `report-buggy`, trace `test-results/tests-ui-test-auth-py-test-login-empty-form-shows-required-errors-chromium/trace.zip`.

![BUG-06: Bấm Login khi hai ô đang trống lại hiện Invalid email or password](screenshots/BUG-06-login-empty-form.png)

---

### BUG-07 — Form Contact báo sai `"Subject is required"` dù đã chọn chủ đề và bỏ qua kiểm tra tệp khác rỗng

- **Chức năng & Môi trường:** Liên hệ (`/#/contact`) · BUGGY UI · Commit `b484a44` ([CI Run #15](https://github.com/hanhhanh0508/final-toolshop-nhomHHK/actions/runs/48575377710)).
- **Các bước tái hiện:**
  1. Mở trang `/#/contact`, điền đầy đủ Họ, Tên, Email hợp lệ, chọn `Subject` là `Customer service` và nhập `Message` dài hơn 50 ký tự.
  2. Đính kèm tệp `feedback.txt` có chứa nội dung văn bản (khác 0 byte).
  3. Bấm nút `Send` và quan sát các thông báo lỗi `[data-test$='-error']`.
- **Mong đợi:** Không báo lỗi trường `Subject`, và hiển thị duy nhất 1 lỗi kiểm tra tệp đính kèm `["File should be empty."]`.
- **Thực tế:** Dù dropdown `Subject` đang hiển thị rõ `Customer service`, hệ thống lại báo lỗi đỏ **`["Subject is required"]`** và không hiển thị thông báo kiểm tra dung lượng tệp `feedback.txt`.
- **Test phát hiện:** `tests/ui/test_contact.py::test_contact_non_empty_attachment_displays_single_file_empty_error[chromium]` (`UI-14`).
- **Bằng chứng:** Artifact `report-buggy`, trace `test-results/tests-ui-test-contact-py-test-contact-non-empty-attachment-displays-single-file-empty-error/trace.zip`.

![BUG-07: Ô Subject đã chọn Customer service nhưng vẫn báo lỗi Subject is required](screenshots/BUG-07-contact-subject-attachment.png)

---

### BUG-08 — Sai chính tả nhãn thanh điều hướng `"Contakt"` (kèm `"Serch"` và `"Sorth"`)

- **Chức năng & Môi trường:** Thanh điều hướng & Trang chủ (`/#/`) · BUGGY UI · Commit `b484a44` ([CI Run #15](https://github.com/hanhhanh0508/final-toolshop-nhomHHK/actions/runs/48575377710)).
- **Các bước tái hiện:**
  1. Mở trang chủ `/#/`.
  2. Quan sát văn bản hiển thị trên liên kết liên hệ (`data-test="nav-contact"`), nút bấm tìm kiếm (`data-test="search-submit"`) và tiêu đề mục sắp xếp.
- **Mong đợi:** Các nhãn hiển thị đúng chính tả tiếng Anh chuẩn: `"Contact"`, `"Search"`, `"Sort"`.
- **Thực tế:** Liên kết liên hệ trên header hiển thị **`"Contakt"`** (`Locator expected to have text 'Contact', Actual value: Contakt`), nút tìm kiếm hiển thị **`"Serch"`** và mục sắp xếp hiển thị **`"Sorth"`**.
- **Test phát hiện:** `tests/ui/test_navigation.py::test_navigation_header_and_search_show_correct_labels[chromium]` (`UI-16`).
- **Bằng chứng:** Artifact `report-buggy`, trace `test-results/tests-ui-test-navigation-py-test-navigation-header-and-search-show-correct-labels-chromium/trace.zip`.

![BUG-08: Nhãn Contakt trên thanh header và Sorth ở cột trái](screenshots/BUG-08-navigation-typos.png)

---

### BUG-09 — Trang chủ không hiển thị thông báo `"There are no products found."` khi danh sách rỗng

- **Chức năng & Môi trường:** Hiển thị trạng thái rỗng trên danh mục sản phẩm (`/#/`) · BUGGY UI · Commit `b484a44` ([CI Run #15](https://github.com/hanhhanh0508/final-toolshop-nhomHHK/actions/runs/48575377710)).
- **Các bước tái hiện:**
  1. Giả lập phản hồi `GET /products` trả về `data: []`, `total: 0` (hoặc nhập từ khóa không tồn tại `nonexistent_tool_xyz_999` vào ô tìm kiếm và bấm tìm).
  2. Quan sát vùng lưới sản phẩm và tìm phần tử thông báo `data-test="no-results"`.
- **Mong đợi:** Khi không có sản phẩm nào khớp điều kiện, giao diện hiển thị rõ thông báo `"There are no products found."` để người dùng biết tìm kiếm/danh mục đã hoàn tất nhưng không có kết quả.
- **Thực tế:** Vùng danh sách bên phải để trắng hoàn toàn, không hiển thị phần tử `no-results` (`Actual value: None`), đồng thời vùng `data-test="search_completed"` khi tìm từ khóa không tồn tại bị giữ ở trạng thái `hidden`.
- **Test phát hiện:**
  - `tests/ui/test_network.py::test_network_mock_empty_products_displays_no_results[chromium]` (`NET-02`)
  - Test trùng nguyên nhân đã gộp: `tests/ui/test_search.py::test_search_nonexistent_keyword_displays_no_results_message[chromium]` (`UI-02`)
- **Bằng chứng:** Artifact `report-buggy`, trace `test-results/tests-ui-test-network-py-test-network-mock-empty-products-displays-no-results-chromium/trace.zip` và `test-results/tests-ui-test-search-py-test-search-nonexistent-keyword-displays-no-results-message-chromium/trace.zip`.

![BUG-09: Lưới sản phẩm trắng trơn không có thông báo khi danh sách trả về rỗng](screenshots/BUG-09-empty-products-message.png)

---

### BUG-10 — Thanh điều hướng hiển thị `"User Data not found"` thay vì tên tài khoản đã đăng nhập

- **Chức năng & Môi trường:** Trang tài khoản người dùng (`/#/account`) · BUGGY UI · Commit `b484a44` ([CI Run #15](https://github.com/hanhhanh0508/final-toolshop-nhomHHK/actions/runs/48575377710)).
- **Các bước tái hiện:**
  1. Đăng ký tài khoản mới có `first_name="QA"`, `last_name="Bot"` và đăng nhập thành công (fixture `logged_in_page` đã khôi phục đầy đủ cả `storage_state` và `sessionStorage`).
  2. Mở trang `/#/account`, xác nhận trang `My account` tải thành công và đọc tên hiển thị trên menu người dùng (`nav-user-menu`).
- **Mong đợi:** Menu tài khoản trên thanh điều hướng hiển thị họ tên người dùng đang đăng nhập là `"QA Bot"`.
- **Thực tế:** Dù người dùng đã vào đúng trang `My account` (các mục `Favorites`, `Profile`, `Invoices`, `Messages` hiển thị đầy đủ), nút `data-test="nav-user-menu"` lại hiển thị **`" User Data not found "`**.
- **Test phát hiện:** `tests/ui/test_account.py::test_account_logged_in_user_sees_own_name[chromium]` (`UI-15`).
- **Bằng chứng:** Artifact `report-buggy`, trace `test-results/tests-ui-test-account-py-test-account-logged-in-user-sees-own-name-chromium/trace.zip`.

![BUG-10: Trang My account đã mở nhưng menu góc trên bên phải hiện User Data not found](screenshots/BUG-10-account-user-menu.png)

---

## 4. Các lượt thất bại không tính vào số lỗi (Phân loại theo Mục 2 & Mục 3.13)

| Test | Phân loại | Quan sát thực tế trong `report-buggy.html` | Lý do không tính / Liên hệ |
|---|---|---|---|
| `tests/api/test_carts_api.py::test_cart_add_quantity_two_persists_matching_product` (`API-09`) | **Khác biệt môi trường** | `POST /carts` trả về HTTP `404` ở bước khởi tạo fixture `new_cart`. | Đề bài (Trang 1, Mục 2) nêu rõ bản BUGGY chưa có endpoint `/carts`. Fixture đã gắn nhãn phân loại khác môi trường, không tính là lỗi ứng dụng. |
| `tests/ui/test_search.py::test_pagination_next_button_loads_second_page_products[chromium]` (`UI-04`) | **Khác biệt markup phiên bản UI** | `home.pagination_pages.count()` trả về `0` với selector Bootstrap `ul.pagination li.page-item...`. | Bản PROD dùng phân trang Bootstrap `<ul class="pagination">`, còn bản BUGGY dùng component `<ul class="ngx-pagination">`. Đây là khác biệt cấu trúc DOM giữa hai phiên bản nên nhóm không tính thành lỗi. |
| `tests/ui/test_cart.py::test_cart_continue_shopping_returns_product_list[chromium]` (`UI-10`) | **Khác biệt phiên bản giao diện** | `TimeoutError` khi chờ `get_by_role("button", name="Continue Shopping")` tại `/#/checkout`. | Giao diện giỏ hàng của bản BUGGY chỉ thiết kế nút `Proceed to checkout`, chưa có nút `Continue Shopping` như bản PROD mới hơn. Nhóm phân loại thận trọng vào nhóm khác biệt phiên bản. |
| `tests/ui/test_search.py::test_search_valid_keyword_displays_matching_products[chromium-wrench]` (`UI-01`) | **Trùng nguyên nhân gốc** | Lưới UI hiển thị 4 sản phẩm trong đó có tua vít và cưa đĩa khi tìm `wrench`. | Cùng nguyên nhân dữ liệu tìm kiếm với `API-03`, đã gộp chung vào **`BUG-01`** theo quy tắc Mục 3.13. |
| `tests/ui/test_search.py::test_search_nonexistent_keyword_displays_no_results_message[chromium]` (`UI-02`) | **Trùng nguyên nhân gốc** | Khi kết quả tìm kiếm rỗng, khối `search_completed` bị ẩn và thiếu thông báo không có sản phẩm. | Cùng nhóm hành vi hiển thị trạng thái danh sách rỗng với `NET-02`, đã gộp chung vào **`BUG-09`** theo quy tắc Mục 3.13. |
