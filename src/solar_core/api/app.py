"""FastAPI service — front-end HTML (ui/) gọi backend lõi.

Khung tối thiểu: health-check + endpoint /layout (G1.0). Chạy:
    uvicorn solar_core.api.app:app --reload

ROADMAP: G1.0 (nối UI hiện tại gọi backend). Trạng thái: SKELETON.
"""

from __future__ import annotations

from fastapi import FastAPI

from solar_core import __version__

app = FastAPI(title="solar_core API", version=__version__)


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "version": __version__}


@app.post("/layout")
def layout() -> dict:
    """Nhận project JSON → rải lưới → trả tables/GeoJSON. (G1.0 — chưa hiện thực.)"""
    raise NotImplementedError("G1.0: nối layout.grid.generate_layout")
