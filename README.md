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
