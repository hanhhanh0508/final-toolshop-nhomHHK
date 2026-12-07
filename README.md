# Toolshop Automation – Đồ án cuối kỳ Nhóm HHK

Bộ kiểm thử tự động cho ứng dụng Toolshop sử dụng Python, `pytest`, `Playwright` và `pytest-bdd`.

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

## Phần Khôi — đợt fixtures và API (AI hỗ trợ)

Nhánh `feature/khoi-fixtures-api` kế thừa PR #2 của Huyền để dùng `LoginPage`
và CI, không sửa cấu hình hoặc các test của Huyền. Phần mới: fixtures dùng chung,
API-01→04 và API-09. UI-07→10 để đợt kế tiếp; chưa coi phần Khôi đã hoàn thành.

Chạy riêng: `python -m pytest tests/api -n 2 -v` (9 lượt từ 5 nhóm ca).
Huyền dùng lại `test_user`, `auth_token`, `auth_headers`, `auth_state`, `logged_in_page`;
truyền `headers=auth_headers` từng request, không đặt token vào context `api` chung.
Hạnh tiếp tục dùng nguyên giao diện `ProductPage`/`CartPage` cho BDD.

### Nhật ký AI của Khôi

| Phần | Công cụ | Nội dung hỗ trợ | Trạng thái |
|---|---|---|---|
| `conftest.py`, `tests/api/test_products_api.py`, `tests/api/test_carts_api.py` | Codex | Soạn fixtures và 5 nhóm API test | Bản `AI draft`; chờ kiểm thử và hiệu chỉnh. Khôi cần tự rà soát, giải thích code trước khi nộp. |
