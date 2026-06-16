# Backlog theo phase

> Trích từ [`ROADMAP.md`](ROADMAP.md) (v0.3, 2 giai đoạn). Mỗi mục định dạng để **seed GitHub
> issue/milestone** sau (khi có gh/connector). Nhãn đề xuất: `enhancement`, phase (`G1.0`…`P6`),
> milestone (`GĐ1`/`GĐ2`). Acceptance là điều kiện đóng issue.

## Milestone: GIAI ĐOẠN 1 — Thiết kế cơ sở (giao được)

### G1.0 — Nền tảng & di trú
- [ ] **`io/dxf_io` đọc**: LWPOLYLINE/POLYLINE đa layer + `$INSUNITS`. *Acc:* đọc đúng ranh/exclusion + quy đổi mm→m.
- [ ] **`io/landxml` đọc**: Parcel/Boundary + Alignment (chưa Surface). *Acc:* ra boundaries/roads đúng toạ độ (hoán Y/X).
- [ ] **`layout/grid` parity**: port `generateLayout` (grid + concave + exclusion+setback + stagger + nhiều lô + hole). *Acc:* **số table/kWp khớp** `solar_layout_tool.html` (test hồi quy, tolerance chốt).
- [ ] **`io/geojson`**: model ↔ GeoJSON cho UI. *Acc:* round-trip giữ id.
- [ ] **`api` /layout**: FastAPI nối UI gọi backend. *Acc:* POST project JSON → trả tables/GeoJSON.

### G1.1 — Đặt thiết bị chính (sơ bộ)
- [ ] **`routing/placement`**: cluster ràng buộc kW + tránh exclusion. *Acc:* mỗi inverter trong ngưỡng DC/AC.
- [ ] **Ước lượng cáp trục** (Manhattan × hệ số uốn). *Acc:* ra tổng chiều dài cáp DC/AC/MV sơ bộ.

### G1.2 — Khối lượng chính (BOM cấp 1)
- [ ] **`bom/preliminary`**: đếm module/table/inverter/MV + DC/AC + GCR + diện tích + chu vi + cáp ước lượng. *Acc:* xuất XLSX/CSV "khối lượng chính".

### G1.3 — Compliance 2D + DXF 2D
- [ ] **`compliance/engine`**: nạp `standards/` + chỉ chạy rule `verified` + cảnh báo `effective_date`.
- [ ] **`compliance/checks_geometric`**: PCCC/đường cứu hỏa/HLAT (2D); thiếu rule → default có cờ.
- [ ] **`io/dxf_io` xuất**: DXF 2D layer chuẩn PV-*. *Acc:* mở đúng layer trong Civil 3D.

**Acceptance GĐ1:** dự án mẫu → bố trí 2D + bảng thiết bị + khối lượng chính + DXF 2D.

## Milestone: GIAI ĐOẠN 2 — Bản vẽ thi công (3D chi tiết)

### P1 — Địa hình
- [ ] `terrain/surface` (TIN/Delaunay + STRtree), `slope` (gradeable mask), `drape` (cz + reveal), `cutfill`. *Acc:* mask slope khớp Civil 3D Surface Analysis (sai số < vài %).

### P3 — Tối ưu bố trí (terrain-aware)
- [ ] `layout/optimize`: pack trên mask + pitch biến thiên + metaheuristic. *Acc:* ≥ số table lưới thủ công, không vi phạm slope/proxy.

### P2* — Định tuyến cáp chi tiết
- [ ] `routing/graph` (Dijkstra/Steiner, không cắt dàn) + `cable_sizing` (Vdrop/ampacity IEC 60287). *Acc:* không tuyến nào cắt dàn/exclusion; Vdrop trong ngưỡng.

### P4 — PVsyst Interface
- [ ] `pvsyst/export_horizon` (.HOR), `export_scene`, `import_results`. *Acc:* PVsyst nhập `.HOR`; đọc PR/yield ngược.

### P5 — BOM chi tiết, Datasheet, Báo cáo tuân thủ
- [ ] `bom/takeoff` (cọc/thép/cáp/đào rãnh/san gạt/tiếp địa/chống sét), `datasheet`, `compliance/report`, `bom/register` (sổ bản vẽ + rollup Nhóm C).

### P6 — Round-trip Civil 3D
- [ ] Layer/blocks chuẩn, cáp 3D, COGO points, chu vi (hàng rào/CCTV/Meteo), xuất DWG.

## Hạ tầng (không thuộc phase)
- [ ] Bộ dữ liệu mẫu `data/samples/` (LandXML + DXF mm + DEM) — xem `IO_EXCHANGE.md §8`.
- [ ] Tạo GitHub Milestones (GĐ1/GĐ2) + Issues từ file này.
