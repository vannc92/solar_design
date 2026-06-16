"""I/O DXF.

Doc LWPOLYLINE/POLYLINE da layer (thay dxf-parser JS), doc $INSUNITS; ghi DXF 2D layer chuan (PV-*).

ROADMAP: G1.0 / G1.3. Xem docs/ROADMAP.md & docs/DATA_MODEL.md.
Trang thai: STUB -- khung chuyen nghiep, chua hien thuc.
"""

from __future__ import annotations


def read_dxf(path: str) -> dict:
    """Doc DXF -> boundaries/exclusions theo layer."""
    raise NotImplementedError("G1.0")


def write_dxf_2d(project, path: str) -> None:
    """Xuat DXF 2D (ezdxf R2018) layer chuan."""
    raise NotImplementedError("G1.3")
