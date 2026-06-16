# Đóng góp & quy trình phát triển

> Repo nội bộ (proprietary). Tài liệu này chuẩn hoá cách làm việc để code & lịch sử git sạch.

## 1. Môi trường

```bash
# Python >= 3.11 (khuyến nghị tạo venv)
python -m venv .venv
# Windows: .venv\Scripts\activate   |   *nix: source .venv/bin/activate

python -m pip install -e ".[dev]"   # base + dev (ruff, mypy, pytest, pre-commit)
pre-commit install                   # bật hook chạy ruff trước mỗi commit
```

Phụ thuộc nặng tách theo extras khi cần: `".[terrain]"`, `".[routing]"`, `".[solar]"`, `".[api]"`, hoặc `".[all]"`.

## 2. Nhánh

- `main` — luôn xanh (CI pass). Không commit trực tiếp khi đã vào pha code.
- Nhánh việc theo **phase**: `feature/<phase>-<mô-tả>`, ví dụ:
  - `feature/g1.0-dxf-io`, `feature/g1.0-grid-parity`
  - `feature/p1-terrain-slope`, `feature/p2-cable-routing`
- Sửa lỗi: `fix/<mô-tả>`; tài liệu: `docs/<mô-tả>`.

## 3. Commit — Conventional Commits

`<type>(<scope>): <mô tả ngắn>` — type: `feat` `fix` `docs` `chore` `refactor` `test` `perf` `ci`.
Scope nên là module/phase: `io`, `layout`, `routing`, `g1.0`, `p1`…

```
feat(layout): port generateLayout đạt parity với tool HTML (G1.0)
fix(io): đọc đúng $INSUNITS cho DXF đơn vị mm
```

## 4. Kiểm tra trước khi mở PR

```bash
python -m pytest                       # test xanh
python -m ruff check src tests         # lint sạch
python -m ruff format --check src tests # format đúng
python -m mypy                         # (khuyến nghị) type sạch
```

`pre-commit run --all-files` chạy gộp ruff + các hook vệ sinh.

## 5. Pull Request

- Mở PR vào `main`, điền sẵn checklist trong template.
- Mỗi PR nên gắn với **một phase/đầu việc** trong [`docs/BACKLOG.md`](docs/BACKLOG.md) và trỏ
  mục tương ứng trong [`docs/ROADMAP.md`](docs/ROADMAP.md).
- CI phải xanh; có test cho logic mới (đặc biệt **parity G1.0** cần test hồi quy đối chiếu tool HTML).

## 6. Bản đồ phase

Xem [`docs/ROADMAP.md`](docs/ROADMAP.md) (2 giai đoạn) và [`docs/DATA_MODEL.md`](docs/DATA_MODEL.md)
(mô hình dữ liệu chung). Mọi module đọc/ghi cùng `solar_core.model`.
