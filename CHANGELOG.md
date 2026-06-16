# Changelog

Mọi thay đổi đáng chú ý của dự án ghi tại đây.
Định dạng theo [Keep a Changelog](https://keepachangelog.com/vi/1.1.0/);
dự án theo [Semantic Versioning](https://semver.org/lang/vi/).

## [Unreleased]

### Added
- Hồ sơ repo & workspace: `LICENSE` (proprietary), `CONTRIBUTING.md`, `SECURITY.md`,
  `.editorconfig`, `.gitattributes`, `.pre-commit-config.yaml`, mẫu issue/PR, `dependabot.yml`,
  `CODEOWNERS`, cấu hình `.vscode/`, `docs/BACKLOG.md`.
- CI: thêm kiểm `ruff format --check` và job `mypy` (báo cáo).

## [0.1.0] - 2026-06-17

### Added
- Scaffold workspace `solar_core` (src-layout) với 9 sub-package
  (io/terrain/shading/layout/routing/compliance/pvsyst/bom/api) — module STUB map theo phase.
- `model.py`: hiện thực dataclasses theo `DATA_MODEL.md` (gồm nhánh mở FPV + drawing register).
- `config.py`: `DEFAULTS` + đường dẫn thư viện `standards/`.
- `pyproject.toml` (hatchling + extras), cấu hình ruff/mypy/pytest, CI, tests, docs.
- Tài liệu kế hoạch: `ROADMAP.md` v0.3 (2 giai đoạn thiết kế), `DATA_MODEL.md`, `IO_EXCHANGE.md`.
- Thư viện `standards/` (QCVN 26:2025/BCT đã nạp lớp document).

[Unreleased]: https://github.com/vannc92/solar_design/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/vannc92/solar_design/releases/tag/v0.1.0
