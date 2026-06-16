"""Cấu hình & hằng số mặc định toàn cục.

Đường dẫn thư viện chuẩn (standards), dung sai hình học, ngưỡng kỹ thuật mặc định.
Giá trị có thể override qua biến môi trường (xem .env.example) — đọc lười, không bắt buộc.

ROADMAP: G1.0.
"""
from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

# Gốc repo = .../solar_tool (src/solar_core/config.py → lên 3 cấp)
REPO_ROOT = Path(__file__).resolve().parents[2]
STANDARDS_DIR = REPO_ROOT / "standards"
DATA_DIR = REPO_ROOT / "data"


@dataclass
class Defaults:
    """Tham số mặc định — chỉ dùng khi project/rule không cấp giá trị riêng."""

    # Hình học
    geom_tolerance_m: float = 1e-6
    setback_m: float = 5.0              # khoảng lùi mặc định so với ranh

    # Địa hình (P1)
    slope_limit_ew_pct: float = 8.5
    slope_limit_ns_pct: float = 15.0

    # Điện (P2*)
    vdrop_dc_max_pct: float = 3.0
    vdrop_ac_max_pct: float = 1.5
    dc_ac_ratio_range: tuple[float, float] = (1.1, 1.35)

    # Cọc (P1/P5)
    reveal_min_m: float = 0.6
    reveal_max_m: float = 2.5

    # Xuất DXF
    dxf_version: str = "R2018"

    # Đơn vị nguồn → mét (đọc $INSUNITS DXF)
    insunits_scale: dict[int, float] = field(
        default_factory=lambda: {1: 0.0254, 2: 0.3048, 4: 0.001, 5: 0.01, 6: 1.0}
    )


DEFAULTS = Defaults()


def get_standards_dir() -> Path:
    """Thư mục thư viện luật (registry.json). Override qua SOLAR_STANDARDS_DIR."""
    return Path(os.environ.get("SOLAR_STANDARDS_DIR", STANDARDS_DIR))
