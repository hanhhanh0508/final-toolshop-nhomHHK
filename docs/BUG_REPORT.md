# Báo cáo lỗi Toolshop của nhóm HHK

## Lượt chạy và phạm vi

Nhóm đối chiếu cùng một phiên bản bộ test trên PROD và BUGGY. PR #2 đưa CI và UI-11, UI-12 vào main. [CI của commit 06d64b0](https://github.com/hanhhanh0508/final-toolshop-nhomHHK/actions/runs/47837047448)

| Mốc | Commit | PROD | BUGGY | Artifact |
|---|---|---|---|---|
| Sau PR #2, trước khi ghép toàn bộ test | `06d64b0` | Chromium, Firefox, WebKit thành công | Job thất bại, cần đọc từng ca | `report-buggy` |

## Lỗi đã xác minh

Chờ nhóm đối chiếu report của lượt tích hợp. Mỗi mục bên dưới cần một hành vi sai độc lập đã tái hiện trên BUGGY, với test tương ứng xanh trên PROD.

<!-- Nhân bản khung này cho mỗi lỗi đã xác minh, rồi thay phần hướng dẫn bằng bằng chứng thật.
### BUG-00X — [Tên ngắn gắn với hành vi]
- Chức năng, môi trường, commit, link CI:
- Các bước tái hiện:
  1. [Mở trang/endpoint ...]
  2. [Nhập dữ liệu/hành động ...]
  3. [Quan sát ...]
- Mong đợi:
- Thực tế (đúng chữ/số quan sát trong report):
- Test phát hiện (đường dẫn::tên hàm, cả test trùng nếu có):
- Bằng chứng: ![BUG-00X](screenshots/BUG-00X.png), tên artifact, đường dẫn trace hoặc dòng trong HTML.
-->

## Không tính vào số lỗi

| Test hoặc nhóm test | Phân loại | Quan sát thật | Lý do / liên hệ với lỗi đã có |
|---|---|---|---|
<!-- Ghi các trường hợp có thật: khác dữ liệu, khác môi trường, test sai hoặc site chậm. Gộp các test đỏ vì cùng nguyên nhân vào cùng mã BUG. -->
