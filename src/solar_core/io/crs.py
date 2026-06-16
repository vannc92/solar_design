"""CRS & don vi.

Quy doi CRS (VN2000/UTM) qua pyproj; suy lat/long tu centroid cho pvlib; unit_scale (mm/cm->m).

ROADMAP: G1.0. Xem docs/ROADMAP.md & docs/DATA_MODEL.md.
Trang thai: STUB -- khung chuyen nghiep, chua hien thuc.
"""

from __future__ import annotations


def to_latlon(x: float, y: float, epsg: int) -> tuple[float, float]:
    """Chieu (x,y) o EPSG -> (lat, lon) cho pvlib."""
    raise NotImplementedError("G1.0")
