# solar_core — Lõi thiết kế nhà máy điện mặt trời

[![CI](https://github.com/vannc92/solar_design/actions/workflows/ci.yml/badge.svg)](https://github.com/vannc92/solar_design/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.11%2B-blue)
![License](https://img.shields.io/badge/license-Proprietary-red)

> Quy trình đóng góp: [`CONTRIBUTING.md`](CONTRIBUTING.md) · Kế hoạch đầu việc: [`docs/BACKLOG.md`](docs/BACKLOG.md)

Công cụ tự động hóa thiết kế nhà máy điện mặt trời **mặt đất**: bố trí dàn pin (2D),
phân tích địa hình (3D), định tuyến cáp, bóc tách khối lượng (BOM), kiểm tra tuân thủ
QCVN/IEC, tích hợp **Civil 3D** (LandXML vào · DXF/DWG ra) và **PVsyst** (.HOR/scene).

> Kế hoạch chi tiết: [`docs/ROADMAP.md`](docs/ROADMAP.md) ·
> Mô hình dữ liệu: [`docs/DATA_MODEL.md`](docs/DATA_MODEL.md) ·
> Trao đổi file: [`docs/IO_EXCHANGE.md`](docs/IO_EXCHANGE.md)

## Hai giai đoạn thiết kế

| | Giai đoạn 1 — Thiết kế cơ sở (làm trước) | Giai đoạn 2 — Bản vẽ thi công |
|---|---|---|
| Trọng tâm | **2D · thiết bị chính · khối lượng chính** | **3D chi tiết · khối lượng chi tiết** |
| Module | `io`, `layout.grid`, `routing.placement` (sơ bộ), `bom.preliminary`, `compliance`, xuất DXF 2D | `terrain`, `layout.optimize`, `routing` (chi tiết), `pvsyst`, `bom.takeoff/datasheet/register` |
| Sản phẩm | Bố trí 2D + bảng thiết bị + khối lượng chính + DXF 2D | Hồ sơ thi công + cable schedule + COGO + DWG |

## Cấu trúc

```
solar_tool/
├─ src/solar_core/        # package lõi (src-layout)
│  ├─ model.py            # dataclasses — "ngôn ngữ chung"
│  ├─ config.py           # mặc định & đường dẫn standards
│  ├─ io/                 # dxf_io, landxml, geojson, crs, bom_xlsx
│  ├─ terrain/            # surface, slope, drape, cutfill          (P1)
│  ├─ shading/            # solar, interrow_proxy, horizon          (P4)
│  ├─ layout/             # grid (G1.0), optimize (P3)
│  ├─ routing/            # placement (G1.1), graph, cable_sizing   (P2*)
│  ├─ compliance/         # engine (tiêu thụ rules), checks, report
│  ├─ pvsyst/             # export_horizon/scene, import_results    (P4)
│  ├─ bom/                # preliminary (G1.2), takeoff, datasheet, register (P5)
│  └─ api/                # FastAPI service
├─ standards/             # HỢP ĐỒNG dữ liệu luật (do app pháp lý riêng sinh ra)
├─ ui/                    # front-end HTML
├─ data/samples/          # dữ liệu mẫu kiểm thử
├─ tests/                 # pytest
└─ docs/                  # ROADMAP, DATA_MODEL, IO_EXCHANGE
```

## Bắt đầu

```bash
# Cài đặt (editable) + công cụ dev
python -m pip install -e ".[dev]"

# Chạy test
python -m pytest

# Lint & format
python -m ruff check src tests
python -m ruff format src tests

# Chạy API (cần extra [api])
python -m pip install -e ".[api]"
python -m uvicorn solar_core.api.app:app --reload
```

Phụ thuộc nặng tách thành extras: `terrain`, `routing`, `solar`, `pdf`, `api`, hoặc `all`.

## Ranh giới phạm vi

App là **máy bố trí + tổng hợp khối lượng**, *không* phải máy vẽ toàn bộ hồ sơ điện.
Hạng mục điện/nhị thứ (SLD, rơ-le, SCADA, P&ID…) ở ngoài app — chỉ nạp khối lượng ngược
để gộp BOM. Chi tiết: ROADMAP §3.0 (phân Nhóm A/B/C).

## Trạng thái

🚧 **Khung dự án (scaffold).** `model.py` đã hiện thực; các module khác là **STUB**
có docstring map về phase. Bước tiếp: hiện thực **G1.0** (`io/dxf_io`, `layout/grid` đạt
parity với `solar_layout_tool.html`).
