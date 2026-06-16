"""Chon tiet dien cap.

Chon gauge theo sut ap (DC <= 3%, AC <= 1.5%) + ampacity (IEC 60287). Noi skill chon-cap-nha-may.

ROADMAP: P2*. Xem docs/ROADMAP.md & docs/DATA_MODEL.md.
Trang thai: STUB -- khung chuyen nghiep, chua hien thuc.
"""

from __future__ import annotations


def size_cable(segment, ambient, install_method):
    """Tra gauge_mm2 + Vdrop% + ampacity."""
    raise NotImplementedError("P2*")
