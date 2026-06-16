## Mô tả

<!-- Thay đổi gì, vì sao. -->

## Phase / Backlog

<!-- Trỏ phase trong docs/ROADMAP.md và mục trong docs/BACKLOG.md. -->
- Phase: <!-- G1.0 / G1.1 / P1 / P2* ... -->
- Closes #

## Checklist

- [ ] `python -m pytest` xanh
- [ ] `python -m ruff check src tests` sạch
- [ ] `python -m ruff format --check src tests` đạt
- [ ] (nếu đụng type) `python -m mypy` không lỗi mới
- [ ] Có test cho logic mới (G1.0: kèm test **parity** đối chiếu `solar_layout_tool.html`)
- [ ] Cập nhật docs/CHANGELOG nếu cần
- [ ] Không commit file nặng / secret
