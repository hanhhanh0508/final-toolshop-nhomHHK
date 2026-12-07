# Toolshop Automation – Đồ án cuối kỳ Nhóm HHK

Bộ kiểm thử tự động cho ứng dụng Toolshop sử dụng Python, `pytest`, `Playwright` và `pytest-bdd`.

## Bàn giao phần Khôi — đợt fixtures và API

Nhánh `feature/khoi-fixtures-api` kế thừa **nguyên trạng PR #2 của Huyền** để dùng
`LoginPage` và CI. Không thay đổi workflow/Docker/settings, không merge vào `main`.
Nên duyệt/merge PR #2 trước; sau đó PR của Khôi chỉ còn diff của Khôi, Huyền review.
Hạnh vẫn dùng nguyên hàm của `ProductPage`/`CartPage` cho BDD.
**UI-07→10 chưa triển khai trong đợt này.**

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

`tests/api/` có **5 nhóm, 9 lượt test**. `checks/` chỉ kiểm tra chất lượng fixtures,
không tính thêm vào 17 UI/9 API của bài, không thay thế UI-15/API-05→08 của Huyền;
pytest mặc định chỉ thu thập `tests/`. Kiểm tra contracts mock toàn bộ request;
kiểm tra handoff dùng tài khoản riêng trên môi trường được chọn.

Máy có ROS tự thêm plugin ngoài venv: nếu pytest báo lỗi từ `/opt/ros`, chạy cùng
lệnh với tiền tố `env -u PYTHONPATH -u PYTHONHOME`; không sửa requirements để cài thêm ROS.

### Kết quả kiểm tra cục bộ của đợt Khôi

| Lượt chạy | Kết quả / giới hạn |
|---|---|
| PROD, `pytest tests/api -n 2` | 9 passed. |
| PROD, bản hiệu chỉnh: `pytest tests checks --browser chromium --browser firefox -n 2` | **31 passed**: 13 lượt trong bộ bài (9 API + 2 UI Huyền × 2 browser), 18 lượt kiểm tra nội bộ. Không phải 31 test nghiệp vụ mới. |
| BUGGY, nguyên `tests/`, Chromium, `-n 2`, không rerun | 8 passed, 2 failed, 1 setup error. `wrench` trả cả Angled Spanner/Phillips Screwdriver/Circular Saw; UI-12 thiếu required errors; `/carts` 404 là **khác môi trường**, không tính bug. |
| BUGGY, `checks/test_auth_handoff.py` sau sửa locator | API bearer đúng user, request ẩn danh vẫn 401. Hai context browser đều nhận `/users/me` 200 đúng email, nhưng đều fail nhãn menu: `User Data not found` thay vì `QA Bot`. Cùng một lỗi hiển thị, không tính hai lỗi. Bàn giao Huyền xác nhận trong UI-15. |
| WebKit cục bộ | Chưa chạy được: máy thiếu `libavif16`. Không tự sửa gói hệ thống; Huyền kiểm setup/CI. |
| GitHub CI / Docker của nhánh Khôi | Chưa chạy: chưa push/mở PR; Docker daemon cục bộ chưa hoạt động. Không lấy CI xanh của PR #2 làm bằng chứng cho code mới. |

Report cục bộ (được gitignore): `report-khoi-final-prod.html`,
`report-khoi-buggy.html`, `report-khoi-handoff-buggy.html`.
Ảnh/trace BUGGY: `test-results/khoi-buggy/` và
`test-results/khoi-handoff-buggy-confirmed/`. Huyền cần chọn bằng chứng, ghi vào
`docs/BUG_REPORT.md` ở đợt tổng hợp; chưa coi báo cáo lỗi của nhóm đã hoàn tất.
Không commit state đăng nhập hoặc trace thô có thể chứa token.

### Nhật ký AI của Khôi

| Phần | Công cụ / bản nháp | Điểm rà soát | Hiệu chỉnh |
|---|---|---|---|
| Fixtures + API | Codex, commit `babf57c` (`AI draft`) | API cart chỉ kiểm `ok`, chưa dọn giỏ; fallback register chỉ đọc lỗi phẳng | Kiểm đúng HTTP 200 theo Swagger, cleanup giỏ riêng trong finally, hỗ trợ lỗi address phẳng/lồng và không retry lỗi khác. |
| Phiên dùng chung | Codex | Cần chứng minh isolation và khôi phục sessionStorage đúng origin; menu BUGGY dùng test id khác | Thêm kiểm tra contracts/handoff, kiểm `/users/me` bằng phiên browser, giữ tên `nav_menu` và thêm test-id dự phòng. |

Việc hiệu chỉnh và chạy kiểm tra ở đợt này vẫn do **Codex hỗ trợ**, không tự nhận là
Khôi đã review thủ công. Khôi cần đọc lại, tự giải thích code và Huyền review PR
trước khi nộp. Commit hiệu chỉnh được lưu riêng sau `AI draft`.

## Thành viên nhóm HHK

- **Lê Thị Đức Hạnh**: `HomePage`, `ContactPage`, `data/search_keywords.json`, kiểm thử UI tìm kiếm/sắp xếp/phân trang/lọc/thanh trượt giá/liên hệ (`UI-01` → `UI-06`, `UI-13` → `UI-14`), giả lập mạng (`NET-01` → `NET-03`), và kịch bản BDD (`shopping.feature`).
- **Lưu Thị Ánh Huyền**: Kiểm thử xác thực, quy trình CI/CD 3 trình duyệt, job BUGGY và tổng hợp `BUG_REPORT.md`.
- **Khôi**: `BasePage`, `conftest.py`, kiểm thử UI sản phẩm/giỏ hàng và bộ kiểm thử API.

## Hướng dẫn cài đặt và chạy kiểm thử

```bash
cp .env.example .env
python -m venv .venv
# Windows PowerShell:
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
playwright install
pytest -v
```

Chạy riêng bộ smoke hoặc BDD:

```bash
pytest -m smoke -v
pytest tests/bdd -v
```
