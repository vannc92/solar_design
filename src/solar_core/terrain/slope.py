"""Slope & Aspect.

Tinh slope (%) & aspect moi mat/o; raster hoa heatmap; loc gradeable mask (E-W <= nguong, uu tien Nam).

ROADMAP: P1. Xem docs/ROADMAP.md & docs/DATA_MODEL.md.
Trang thai: STUB -- khung chuyen nghiep, chua hien thuc.
"""

from __future__ import annotations


def gradeable_mask(surface, slope_limit_ew: float, slope_limit_ns: float):
    """Polygon vung kha dung sau loc slope/aspect."""
    raise NotImplementedError("P1")
