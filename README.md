# Toolshop Automation – Đồ án cuối kỳ Nhóm HHK

Bộ kiểm thử tự động cho ứng dụng Toolshop sử dụng Python, `pytest`, `Playwright` và `pytest-bdd`.

## Thành viên nhóm HHK

| Thành viên | Phần phụ trách chính |
|---|---|
| **Lê Thị Đức Hạnh** | `pages/home_page.py`, `pages/contact_page.py`, `data/search_keywords.json`, 8 ca UI (`UI-01` → `UI-06`, `UI-13` → `UI-14`), 3 ca giả lập mạng (`NET-01` → `NET-03`), BDD (`shopping.feature` & `test_shopping_bdd.py`), review PR cho Huyền. |
| **Lưu Thị Ánh Huyền** | `pages/login_page.py`, kiểm thử UI xác thực & tài khoản (`UI-11`, `UI-12`, `UI-15` → `UI-17`), API liên quan, cấu hình CI/CD 3 trình duyệt (`chromium`, `firefox`, `webkit`), job `BUGGY`, tổng hợp `docs/BUG_REPORT.md`, review PR cho Khôi. |
| **Khôi** | `pages/base_page.py`, `conftest.py`, fixtures chung & kiểm thử API, kiểm thử UI sản phẩm/giỏ hàng, review PR cho Hạnh. |

## Hướng dẫn cài đặt và chạy kiểm thử

```powershell
Copy-Item .env.example .env
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
playwright install
pytest -v
```

Các lệnh chạy theo phân hệ:

```powershell
# Chạy kiểm thử nhanh (Smoke)
pytest -m smoke -v

# Chạy riêng bộ BDD
pytest tests/bdd -v

# Chạy trên môi trường BUGGY (không sửa assertion)
$env:BASE_URL="https://with-bugs.practicesoftwaretesting.com"
$env:API_URL="https://api-with-bugs.practicesoftwaretesting.com"
$env:ROUTE_PREFIX="/#"
pytest --browser chromium --tracing retain-on-failure --screenshot only-on-failure
```

## Bảng Test Case phần Hạnh phụ trách (12 kịch bản cốt lõi)

| Mã ca | Tên hàm kiểm thử | File | Dữ liệu đầu vào | Kết quả mong đợi |
|---|---|---|---|---|
| `UI-01` | `test_search_valid_keyword_displays_matching_products` | `tests/ui/test_search.py` | `data/search_keywords.json` (`pliers`, `hammer`, `saw`, `wrench`) | `search_completed` hiển thị, danh sách > 0 sản phẩm, mọi tên khớp từ khóa. |
| `UI-02` | `test_search_nonexistent_keyword_displays_no_results_message` | `tests/ui/test_search.py` | `"nonexistent_tool_xyz_999"` | Hiển thị 0 thẻ sản phẩm và thông báo `"There are no products found."`. |
| `UI-03` | `test_sort_products_by_price_orders_displayed_prices` | `tests/ui/test_search.py` | `price,asc`, `price,desc` | Toàn bộ dãy giá trên trang được sắp xếp đúng chiều tăng/giảm dần. |
| `UI-04` | `test_pagination_next_button_loads_second_page_products` | `tests/ui/test_search.py` | Danh mục > 1 trang | Bấm `Next` chuyển sang trang `2`, danh sách sản phẩm khác rỗng và khác trang 1 (không hard-code tổng số sản phẩm). |
| `UI-05` | `test_filter_hammer_category_displays_only_hammer_products` | `tests/ui/test_filter.py` | Danh mục `Hammer` | Checkbox `Hammer` được chọn, mọi sản phẩm hiển thị đều chứa `"hammer"` (không phân biệt hoa/thường). |
| `UI-06` | `test_filter_price_slider_max_twenty_displays_products_within_limit` | `tests/ui/test_filter.py` | Thanh trượt giá tối đa về `20` (`PageDown`) | Chờ phản hồi mạng hoàn tất, `aria-valuenow == "20"`, mọi giá sản phẩm hiển thị `<= 20`. |
| `UI-13` | `test_contact_empty_form_displays_required_field_errors` | `tests/ui/test_contact.py` | Form Contact để trống | Hiển thị đủ 2 lỗi `"Subject is required"` và `"Message is required"`. |
| `UI-14` | `test_contact_non_empty_attachment_displays_single_file_empty_error` | `tests/ui/test_contact.py` | Điền hợp lệ + tệp `.txt` khác rỗng (`tmp_path`) | Chỉ xuất hiện duy nhất 1 lỗi `["File should be empty."]`. |
| `NET-01` | `test_network_abort_image_requests_keeps_product_list_visible` | `tests/ui/test_network.py` | `route.abort()` đuôi ảnh | Ít nhất 1 request ảnh bị chặn, danh sách sản phẩm vẫn hiển thị bình thường. |
| `NET-02` | `test_network_mock_empty_products_displays_no_results` | `tests/ui/test_network.py` | Mock `/products` trả `data: []` | Hiển thị 0 sản phẩm và thông báo `"There are no products found."`. |
| `NET-03` | `test_network_mock_products_http_500_keeps_search_usable` | `tests/ui/test_network.py` | Mock `/products` trả HTTP `500` | Hiển thị 0 sản phẩm, ô tìm kiếm vẫn nhập liệu và tương tác bình thường. |
| `BDD` | `test_bdd_search_and_add_multiple_items_updates_cart_total` | `tests/bdd/test_shopping_bdd.py` | `pliers` (SL `2`), `hammer` (SL `3`) | Tìm sản phẩm, thêm đúng số lượng vào giỏ và xác nhận tổng tiền khớp `đơn giá × số lượng`. |

## Nhật ký sử dụng AI và tự hiệu chỉnh (AI Draft → Human Refinement)

| Hạng mục | Bản nháp AI (`AI draft`) | Vấn đề phát hiện khi rà soát | Cách tự chỉnh sửa hoàn chỉnh |
|---|---|---|---|
| `HomePage.set_max_price` & `UI-06` (`pages/home_page.py`, `tests/ui/test_filter.py`) | Dùng CSS `.ngx-slider-pointer-max` và bấm cứng 4 lần `PageDown` không chờ phản hồi mạng. | Sai thứ tự ưu tiên locator và gây race condition đọc giá cũ trước khi API trả kết quả mới. | Đổi sang `get_by_role("slider", name="ngx-slider-max")`, lặp theo `aria-valuenow` kết hợp `expect_response()` cho từng bước và đồng bộ DOM bằng `expect()`. |
| `UI-14` (`tests/ui/test_contact.py`) | Upload tệp `.txt` có nội dung rồi bấm gửi ngay khi các ô bắt buộc đang trống. | Xuất hiện hàng loạt lỗi trường bắt buộc thay vì chỉ 1 lỗi duy nhất `["File should be empty."]`. | Điền hợp lệ các trường `first_name`, `last_name`, `email`, `subject`, `message` (>= 50 ký tự) trước khi đính kèm tệp từ `tmp_path`. |
| `UI-04` (`pages/home_page.py`, `tests/ui/test_search.py`) | Dùng CSS cho nút Next và kiểm tra cứng `count() == 9`, chưa chờ API trang 2. | Dễ gãy khi dữ liệu thay đổi và vi phạm nguyên tắc không phụ thuộc số lượng cố định. | Dùng `get_by_label("Next")`, bọc `expect_response()`, kiểm tra động `pagination_pages.count() > 1` và đối chiếu danh sách sản phẩm trang 2 khác trang 1. |
