# Chính sách bảo mật

## Báo cáo lỗ hổng

Đây là repo nội bộ (private, proprietary). Nếu phát hiện vấn đề bảo mật, **không** mở issue công khai.
Báo riêng cho chủ sở hữu: **vannc1912@gmail.com**. Vui lòng kèm mô tả, bước tái hiện, và ảnh hưởng dự kiến.

## Phạm vi được hỗ trợ

| Phiên bản | Hỗ trợ |
|---|---|
| `main` (0.1.x) | ✅ |

## Nguyên tắc với secret

- **Không** commit secret/credential/token/khóa API vào repo. `.env` đã nằm trong `.gitignore`;
  chỉ commit `.env.example` (không chứa giá trị thật).
- Dữ liệu dự án thật (toạ độ, hồ sơ) chỉ giữ trong repo **private**; cân nhắc ẩn danh khi dùng làm mẫu.
- Phụ thuộc được Dependabot theo dõi cập nhật bảo mật hàng tuần (xem `.github/dependabot.yml`).
