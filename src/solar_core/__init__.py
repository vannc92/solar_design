"""solar_core — lõi tính toán thiết kế nhà máy điện mặt trời mặt đất.

Tổ chức theo 2 giai đoạn thiết kế (xem docs/ROADMAP.md):
  GĐ1 (2D · thiết bị chính · khối lượng chính): io, layout.grid, routing.placement
       (sơ bộ), bom.preliminary, compliance, io.dxf_io (xuất 2D).
  GĐ2 (3D chi tiết · khối lượng chi tiết): terrain, layout.optimize, routing (chi
       tiết), pvsyst, bom.takeoff/datasheet/register, shading.

Mô hình dữ liệu chung ở `solar_core.model`.
"""

from __future__ import annotations

__version__ = "0.1.0"
__all__ = ["__version__", "model", "config"]
