# Solar Layout Tool — Lộ trình xây dựng (ROADMAP)

> Phiên bản: 0.3 (draft) · Ngày: 2026-06-17
> Phạm vi: Nâng cấp tool bố trí PV mặt đất (hiện là 1 file HTML 2D) thành hệ thống
> hỗ trợ **bản vẽ thi công**, tích hợp **Civil 3D** qua trao đổi file, lõi tính toán **Python**.
>
> **Thay đổi v0.3:** Tổ chức lại lộ trình theo **2 giai đoạn thiết kế thực tế của dự án**
> (đúng nhịp thiết kế cơ sở → thiết kế kỹ thuật/thi công):
> **GĐ1 (làm trước)** = thiết kế **2D** + **thiết bị chính** + **khối lượng chính** (xây trên **lõi
> Python** mới — không mở rộng HTML); **GĐ2** = **3D chi tiết** + **khối lượng chi tiết** (bản vẽ
> thi công). Đây là thay đổi **ưu tiên**: địa hình 3D (P1) chuyển từ "ưu tiên #1" sang GĐ2. Cáp &
> inverter: **sơ bộ ở GĐ1** (đặt trạm + ước lượng chiều dài), **chi tiết ở GĐ2** (định tuyến + tiết diện + 3D).
>
> **Giữ từ v0.2:** (1) Đã có **PVsyst** → không tự xây mô phỏng sản lượng/bóng; thay bằng
> **PVsyst Interface** + heuristic bóng nội bộ nhẹ làm proxy tối ưu. (2) **Compliance là wedge**
> nhưng hệ **văn bản pháp lý xây thành app/lớp RIÊNG, làm sau**; app chính chỉ *tiêu thụ* rules
> đã verify qua hợp đồng dữ liệu `standards/registry.json` + `rules.json`. (3) Data model **để mở
> cho tracker** (không hard-code fixed-tilt).

---

## 1. Bối cảnh & mục tiêu

### 1.1 Hiện trạng
- Tool hiện tại: `solar_layout_tool.html` (v1.2) — chạy thuần trình duyệt.
- Năng lực: đọc DXF đa layer / CSV ranh, bố trí table fixed-tilt theo lưới (có stagger,
  ranh lõm, nhiều lô, hole, vùng loại trừ có setback), phân cluster inverter theo cột,
  thống kê GCR/kWp, auto-pitch theo bóng đông chí, xuất DXF/CSV, lưu/mở project JSON.
- Giới hạn: **2D thuần** (không cao độ/địa hình), thuật toán đặt theo lưới đơn giản,
  không định tuyến cáp, không bóc tách khối lượng, không round-trip Civil 3D.

### 1.2 Mục tiêu hệ thống mới
1. **Phân tích địa hình & bóng đổ** — đọc bề mặt 3D (TIN) từ Civil 3D, tính slope/aspect,
   vùng khả dụng, drape table lên surface, cut/fill, shading.
2. **Tối ưu bố trí** — đặt table bám địa hình, pitch theo ngân sách bóng, tối đa công suất.
3. **Định tuyến cáp & vị trí inverter** — tối ưu cụm, tuyến cáp DC/AC/MV theo hành lang,
   kiểm tra tiết diện (sụt áp + ampacity).
4. **BOM & Datasheet** — bóc tách khối lượng và bảng thông số tự động.

### 1.3 Quyết định nền tảng (đã chốt)
| Quyết định | Lựa chọn | Lý do |
|---|---|---|
| Tích hợp Civil 3D | **Trao đổi file** (LandXML vào, DXF/DWG ra) | Ít rủi ro, không cần license dev C3D, làm nhanh |
| Lõi tính toán | **Python** | pvlib/shapely/networkx/OR-Tools — JS thuần không kham nổi quy mô utility |
| Sản lượng/bóng | **Đã có PVsyst → xây Interface, không tự mô phỏng** | PVsyst là chuẩn ngành & bankable; tự xây vừa thừa vừa khó tin cậy |
| Tuân thủ QCVN/VN | **Wedge sản phẩm**, nhưng hệ văn bản pháp lý **tách app riêng, làm sau** | Đặc thù VN là lợi thế cạnh tranh; nhưng curate luật là việc pháp lý, độc lập với lõi thiết kế |
| Loại giá đỡ / lắp đặt | **Để mở cho tracker VÀ floating (FPV)**, MVP làm fixed-tilt mặt đất | Tránh hard-code: `mount_type ∈ {fixed, tracker, floating}`; nhánh FPV (đảo phao + bathymetry + cáp động) làm sau khi có dự án nổi |
| Ưu tiên (chia giai đoạn) | **GĐ1: 2D + thiết bị chính + khối lượng chính** (trên lõi Python) → **GĐ2: 3D chi tiết + khối lượng chi tiết** | Giao sản phẩm dùng được cho **thiết kế cơ sở** sớm, đúng nhịp hồ sơ dự án; địa hình 3D (P1) lùi sang GĐ2 |
| Cáp & inverter | **Sơ bộ ở GĐ1** (đặt trạm + ước lượng chiều dài cáp trục), **chi tiết ở GĐ2** (định tuyến hành lang + chọn tiết diện + cáp 3D) | GĐ1 chỉ cần khối lượng chính; sizing/round-trip thuộc bản vẽ thi công |
| Nền tảng GĐ1 | **Lõi Python mới** (`solar_core`), không mở rộng HTML | GĐ1 & GĐ2 chung kiến trúc, không làm lại |

---

## 2. Kiến trúc tổng thể

```
   ┌───────────────────────┐        ┌───────────────────────┐
   │  APP RIÊNG (làm sau)   │        │  PVsyst (đã có license)│
   │  Văn bản pháp lý:      │        │  mô phỏng sản lượng/   │
   │  PDF→document→rules    │        │  bóng (bankable)       │
   └──────────┬────────────┘        └─────────┬──────────────┘
              │ rules.json (verified)          │ .HOR / scene / kết quả
              ▼   (qua standards/registry.json)▼
        Civil 3D                         solar_core (Python)                    Đầu ra
 ┌─────────────────┐   LandXML/DXF   ┌──────────────────────────────┐ DXF/DWG ┌──────────────┐
 │ Surface (TIN)   │ ───────────────▶│ io → terrain → layout →       │────────▶│ Bản vẽ thi   │
 │ Ranh/Parcel     │                 │ routing → compliance → bom    │  XLSX   │ công + layer │
 │ Alignment/Road  │ ◀───────────────│ (pvsyst-if · shading-proxy)   │────────▶│ BOM/Datasheet│
 └─────────────────┘   DWG round-trip└──────────┬───────────────────┘  PDF    └──────────────┘
                                                 │ REST/local (FastAPI)
                                        ┌────────▼────────┐
                                        │ UI (HTML hiện có,│  ← giữ làm front-end, mở rộng 3D
                                        │ mở rộng)         │
                                        └─────────────────┘
```
> **compliance** = *engine tiêu thụ* rules (không tự soạn luật). **pvsyst-if** = interface trao đổi
> với PVsyst. **shading-proxy** = bóng đông chí nhẹ nội bộ chỉ để dẫn dắt tối ưu.

### 2.1 Tech stack
| Lớp | Thư viện |
|---|---|
| Hình học & CRS | `shapely 2.x`, `geopandas`, `pyproj` (VN2000 / UTM) |
| Raster/DEM | `rasterio`, `numpy` |
| TIN / Delaunay | faces từ LandXML hoặc `scipy.spatial` |
| DXF/DWG | `ezdxf` (đọc/ghi DXF), ODA File Converter (DXF→DWG, tùy chọn) |
| Mặt trời (chỉ proxy + horizon) | `pvlib` — vị trí mặt trời cho bóng đông chí & xuất đường chân trời; **không** tự mô phỏng sản lượng |
| PVsyst interface | xuất `.HOR` (horizon), scene 3D; nhập kết quả (PR/yield) |
| Compliance | engine tự viết, **tiêu thụ** `standards/rules.json`; `jsonschema` để validate |
| Đồ thị/Tối ưu | `networkx`, **OR-Tools** (CP-SAT, routing) |
| Bảng/BOM | `pandas`, `openpyxl` |
| Datasheet | `reportlab` hoặc `weasyprint` |
| API/Service | `FastAPI`, `uvicorn`, `pydantic` |
| 3D viz (tùy chọn) | `pyvista` / `trimesh` |

### 2.2 Cấu trúc repo
```
solar_tool/
├─ core/
│  ├─ model.py            # dataclasses/pydantic — "ngôn ngữ chung"
│  ├─ io/                 # landxml.py, dxf_io.py, geojson.py, crs.py, bom_xlsx.py
│  ├─ terrain/            # surface.py, slope.py, drape.py, cutfill.py
│  ├─ shading/            # solar.py, interrow_proxy.py, horizon.py (proxy + xuất .HOR)
│  ├─ layout/             # grid.py, optimize.py
│  ├─ routing/            # placement.py, graph.py, cable_sizing.py
│  ├─ compliance/         # engine.py (tiêu thụ rules), checks_geometric.py, report.py
│  ├─ pvsyst/             # export_scene.py, export_horizon.py, import_results.py
│  └─ bom/                # takeoff.py, datasheet.py
├─ api/                   # FastAPI app
├─ ui/                    # HTML hiện tại (mở rộng)
├─ standards/             # HỢP ĐỒNG dữ liệu luật (registry.json + <SLUG>/rules.json)
│                         #   — NỘI DUNG do app văn bản pháp lý RIÊNG sinh ra, nạp vào đây
├─ tests/                 # pytest + dự án mẫu
├─ data/samples/          # LandXML/DXF mẫu để kiểm thử
└─ docs/                  # ROADMAP.md, DATA_MODEL.md, IO_EXCHANGE.md
```
> `standards/` chỉ là **điểm nạp** (hợp đồng dữ liệu). Việc đọc PDF → soạn `document.json`/`rules.json`
> thuộc **app văn bản pháp lý riêng** (xem §8) — không nằm trong roadmap lõi này.

### 2.3 Nguyên tắc thiết kế
- **Data model là trung tâm**: mọi module đọc/ghi cùng một bộ dataclass (xem `DATA_MODEL.md`).
- **Thuần hàm, không trạng thái toàn cục**: mỗi bước `input model → output model` để dễ test.
- **CRS & đơn vị tường minh** ở mọi nơi (mét, EPSG code) — không giả định ngầm.
- **MVP trước, tối ưu sau**: mỗi phase có bản chạy được trên 1 dự án mẫu trước khi tinh chỉnh.

---

## 3. Các phase

> Tổ chức theo **2 giai đoạn thiết kế**. GĐ1 là một khối **giao được độc lập** (thiết kế cơ sở);
> GĐ2 nhánh ra từ G1.0 (thêm địa hình) và **mở rộng** G1.1 (cáp sơ bộ → chi tiết).
>
> Phụ thuộc:
> ```
>  ┌─────────────────── GIAI ĐOẠN 1 (2D · giao được) ───────────────────┐
>  │ G1.0 Foundation/parity ─▶ G1.1 Đặt thiết bị (sơ bộ) ─▶ G1.2 BOM chính │
>  │                       └────────────────────────────▶ G1.3 Compliance2D + DXF2D
>  └──────────┬─────────────────────────────────┬─────────────────────────┘
>             │ (G1.0 → địa hình)               │ (G1.1 → cáp chi tiết)
>  ┌──────────▼─────────────────────────────────▼──── GIAI ĐOẠN 2 (3D chi tiết) ────┐
>  │ P1 Terrain ─▶ P3 Layout opt ─▶ P2* Routing chi tiết ─┐                          │
>  │                                P4 PVsyst-IF ─────────┴─▶ P5 BOM chi tiết ─▶ P6 C3D
>  └────────────────────────────────────────────────────────────────────────────────┘
>
>   Compliance engine = XUYÊN SUỐT: ràng buộc hình học 2D tiêm vào G1.1/G1.3,
>   chi tiết hóa ở P2*/P3, báo cáo tuân thủ gộp ở P5. Tiêu thụ rules từ app pháp lý riêng (§8).
>   P2* = phần định tuyến/sizing/3D nối tiếp phần "sơ bộ" đã làm ở G1.1.
> ```

### 3.0 Ranh giới phạm vi — Ma trận phủ hạng mục bản vẽ (đối chiếu DS bản vẽ thi công thực tế, 21 mục)

> **Tiêu chí phân định:** hạng mục có **sinh tự động từ hình học** (ranh + địa hình + rules) không?
> Có → **app làm (Nhóm A)**. Không (sơ đồ nguyên lý/nhị thứ/tín hiệu) → **ngoài app (Nhóm C)**,
> app chỉ **tổng hợp khối lượng + quản lý sổ bản vẽ (Nhóm B)**.

**Nhóm A — LÕI app (auto-gen từ hình học) → có trong phase tương ứng:**
| Hạng mục bản vẽ | Phase |
|---|---|
| Layout mảng pin (tọa độ module/chuỗi) | G1.0 / P3 |
| Kết cấu thép giá đỡ (vị trí dầm/xà gồ) | P5 (BOM) + P6 (block) |
| Móng cọc (vị trí + reveal theo SPT/địa hình) | P1 + P5 |
| San nền Cut/Fill + thoát nước mặt | P1 |
| Đường nội bộ (hành lang cáp) | G1.0 (input) / P2\* |
| Định tuyến + cable schedule (DC/AC/MV) | G1.1 (sơ bộ) → P2\* (chi tiết) |
| Đặt trạm MVS / inverter | G1.1 → P2\* |
| Lưới tiếp địa (mạng cọc/dây) | **P5 (mới — ghi rõ)** |
| Bán kính bảo vệ chống sét (kim/cột thu sét) | **P5 (mới — ghi rõ)** |
| Chu vi: hàng rào · CCTV · trạm khí tượng (vị trí điểm/tuyến) | **P6 (mới — ghi rõ)** |

**Nhóm B — App KHÔNG vẽ nhưng TỔNG HỢP:** sổ đăng ký bản vẽ (drawing register) + **gộp BOM** cho cả 21 mục (kể cả mục Nhóm C) → một nơi ra tổng khối lượng + trạng thái hồ sơ. *(Bổ sung vào P5, xem dưới.)*

**Nhóm C — NGOÀI app (ngành điện/nhị thứ — không có "hình học để tối ưu"):**
sân phân phối 110kV (SLD/nhất thứ) · móng MBA T4 + mương dầu · mạch nhị thứ + chỉnh định rơ-le (87T/50/51…) · SCADA signal list (IEC 60870-5-104) · tủ công tơ · BESS PCS/BMS interlock · phòng MV trong nhà · P&ID chữa cháy khí sạch · ring cáp quang.
> Để ở công cụ chuyên ngành (AutoCAD Electrical / ETAP / EE thủ công). App **không xây**;
> chỉ nhận **khối lượng ngược** (giống cách nạp `rules.json`) để gộp BOM. App = *máy bố trí + tổng hợp*, **không** phải *máy vẽ toàn bộ hồ sơ điện*.

---

## GIAI ĐOẠN 1 — Thiết kế 2D · Thiết bị chính · Khối lượng chính (lõi Python)

> **Mục tiêu giao được:** trên 1 dự án mẫu, ra **bố trí 2D** + **bảng thiết bị chính** +
> **bảng khối lượng chính** + **DXF 2D** mở đúng trong Civil 3D — đủ cho hồ sơ **thiết kế cơ sở**.
> Xây trên **lõi Python mới** (`solar_core`), không mở rộng HTML.

### G1.0 — Nền tảng & di trú (= P0 cũ) (~1.5–2 tuần)
**Mục tiêu:** dựng lõi Python, data model, I/O, port logic layout hiện tại đạt *parity*.

Việc:
- [ ] Scaffold repo + môi trường (`pyproject.toml`, lint, pytest, CI).
- [ ] Định nghĩa `core/model.py` theo `DATA_MODEL.md` (+ CRS/units via pyproj).
- [ ] `io/dxf_io.py`: đọc LWPOLYLINE/POLYLINE đa layer (thay dxf-parser JS), ghi DXF (ezdxf).
- [ ] `io/landxml.py`: đọc Parcel/Boundary + Alignment (chưa cần Surface).
- [ ] `layout/grid.py`: port `generateLayout` (grid + concave + exclusion + stagger + nhiều lô + hole).
- [ ] `io/geojson.py`: serialize model ↔ GeoJSON cho UI.
- [ ] `api/`: FastAPI tối thiểu (`/layout`), nối UI hiện tại gọi backend.

**Acceptance:** cùng input → Python cho ra **số table/kWp khớp** tool HTML; DXF xuất ra
mở đúng layer trong Civil 3D. Có test hồi quy đối chiếu.
**Rủi ro:** lệch nhỏ thuật toán JS↔Python (floating point) — chốt tolerance test.

---

### G1.1 — Đặt thiết bị chính (sơ bộ) (~1–1.5 tuần)
**Phạm vi:** phần *placement* của P2 ở mức sơ bộ 2D — đủ cho danh mục thiết bị & khối lượng chính
(KHÔNG sizing, KHÔNG cáp 3D — phần đó để **P2\*** ở GĐ2).

Việc:
- [ ] `routing/placement.py`: đặt inverter/combiner/MV bằng **cluster có ràng buộc kW** (k-means/p-median ràng buộc) + **tránh exclusion**. Nâng cấp cluster hiện tại từ "đếm" → "tối ưu không gian" ở mức cơ bản.
- [ ] **Ước lượng chiều dài cáp trục**: đường chim bay theo hành lang (aisle/đường) từ cụm dàn → inverter → MV, chỉ để **ra khối lượng** — chưa định tuyến tránh-cắt, chưa chọn tiết diện.
- [ ] Kiểm tra **DC/AC ratio** mỗi inverter (Σ kWp dàn ÷ AC rating) trong ngưỡng.

**Output:** vị trí inverter/combiner/MV (2D) · gán dàn→cụm · **tổng chiều dài cáp ước lượng** theo loại.

---

### G1.2 — Khối lượng chính (BOM cấp 1) (~1 tuần)
**Phạm vi:** bản rút gọn của P5 — chỉ **khối lượng chính** cho thiết kế cơ sở/dự toán sơ bộ.

Việc:
- [ ] `bom/takeoff.py` (cấp 1): đếm **module · table · inverter · combiner · trạm MV**; công suất **DC/AC**; **GCR**; **diện tích** (gross/net); **chu vi hàng rào**; **tổng chiều dài cáp ước lượng** (từ G1.1) theo loại DC/AC/MV.
- [ ] Xuất **XLSX/CSV "khối lượng chính"** (`pandas`/`openpyxl`) + bảng **thiết bị chính**.

**Output:** bảng thiết bị chính + bảng khối lượng chính (XLSX/CSV).
**Ghi chú:** chưa bóc cọc theo reveal, thép kg, san gạt, đào rãnh — thuộc **P5 chi tiết** (GĐ2).

---

### G1.3 — Compliance 2D + Xuất DXF 2D (~1 tuần)
Việc:
- [ ] **Hook compliance (hình học 2D):** kiểm khoảng cách PCCC giữa trạm/BESS, **đường xe chữa cháy** (bề rộng/bán kính quay) ở mức 2D — đọc rule `verified` qua `compliance.engine`. Thiếu rule → dùng **default có cờ "chưa kiểm chuẩn"**.
- [ ] `io/dxf_io.py` (xuất): **DXF 2D** layer chuẩn (PV-BOUNDARY/EXCLUSION/TABLE/INVERTER/MV-STATION/CABLE-* dạng polyline 2D, TEXT tag) — Civil 3D mở trực tiếp.

**Output:** nhật ký compliance 2D (pass/fail + `clause_ref`) · **DXF 2D** bản thiết kế cơ sở.

**Acceptance GĐ1 (toàn giai đoạn):** trên 1 dự án mẫu → bố trí 2D + bảng thiết bị chính + bảng
khối lượng chính + DXF 2D mở đúng layer trong Civil 3D. Đây là **mốc giao sản phẩm dùng được đầu tiên**.

---

## GIAI ĐOẠN 2 — Thiết kế 3D chi tiết · Khối lượng chi tiết (bản vẽ thi công)

> Mở rộng GĐ1 lên 3D: thêm **địa hình** (nhánh từ G1.0) và **chi tiết hóa cáp** (P2\* nối tiếp G1.1),
> tối ưu bám địa hình, cầu nối PVsyst, **khối lượng chi tiết**, round-trip Civil 3D.

### Phase 1 (GĐ2) — Phân tích địa hình (~2–3 tuần)
**Input:** LandXML Surface (TIN `<Pnts>/<Faces>`) hoặc DEM GeoTIFF.

Việc:
- [ ] `terrain/surface.py`: đọc TIN (faces có sẵn) hoặc dựng `scipy.spatial.Delaunay`; index không gian (STRtree).
- [ ] `terrain/slope.py`: slope (%) & aspect mỗi mặt/ô; raster hóa để vẽ heatmap.
- [ ] **Gradeable mask**: lọc vùng slope ≤ ngưỡng (mặc định E-W ≤ 8.5%, N-S theo dung sai kết cấu), ưu tiên aspect hướng Nam → polygon "ranh hữu ích".
- [ ] `terrain/drape.py`: nội suy Z mặt cho mỗi table → cao độ + slope cục bộ N-S/E-W.
- [ ] **Pile reveal**: cao độ đỉnh/đáy cọc theo địa hình + giới hạn reveal min/max.
- [ ] `terrain/cutfill.py`: ước lượng cut/fill (mặt thiết kế vs surface) → khối lượng san gạt.

**Output:** polygon mask khả dụng (feed layout) · heatmap slope · bảng cao độ/slope/reveal per table · khối lượng cut/fill.
**Acceptance:** mask slope đối chiếu **đúng** với Surface Analysis của Civil 3D (sai số < vài %).
**Rủi ro:** biến thể LandXML; CRS/đơn vị; TIN lớn → cần lưới hóa/giảm mật độ.

---

### Phase 2\* (GĐ2) — Định tuyến cáp chi tiết & tinh chỉnh trạm (~3–4 tuần)
> Nối tiếp **G1.1** (đã đặt trạm sơ bộ + ước lượng chiều dài). GĐ2 chi tiết hóa: định tuyến
> tránh-cắt theo hành lang, chọn tiết diện, cáp 3D có cao độ/độ chôn.

**Input:** layout table + cụm/trạm sơ bộ (G1.1) + địa hình (P1), ranh, exclusion, alignment (đường) làm hành lang cáp.

Việc:
- [ ] `routing/placement.py` (tinh chỉnh): nâng đặt trạm sơ bộ G1.1 lên **capacitated p-median / k-means có ràng buộc kW** + tránh exclusion (OR-Tools CP-SAT hoặc heuristic) — tối ưu không gian đầy đủ.
- [ ] `routing/graph.py`: dựng graph hành lang theo **aisle + đường** (cáp không cắt qua dàn); Dijkstra từ string-end → inverter; gom trunk DC/AC/MV bằng **MST/Steiner xấp xỉ** về trạm MV.
- [ ] Đếm **giao cắt đường** → hạng mục ống luồn/HDD cho BOM.
- [ ] `routing/cable_sizing.py`: chọn tiết diện theo **sụt áp** (DC ≤ 3%, AC ≤ 1–2%) + **ampacity** (IEC 60287); xuất gauge per đoạn. *Tận dụng skill nội bộ `chon-cap-nha-may`.*
- [ ] **Hook compliance (hình học):** mạng đường + đặt trạm tuân **đường xe chữa cháy** (bề rộng, bán kính quay) & **khoảng cách PCCC giữa trạm/BESS** — đọc từ `compliance.engine` (rules verified). Nếu chưa có rules → dùng tham số mặc định có cờ "chưa kiểm chuẩn".

**Output:** polyline cáp theo loại (DC string / DC main / AC LV / MV) có length & tiết diện · vị trí inverter/combiner/MV · mạng đường · **cable schedule**.
**Chuẩn:** IEC 62548, IEC 60364-7-712, IEC 60287, IEC 60502.
**Acceptance:** tổng chiều dài cáp & số trạm hợp lý với benchmark; **không tuyến nào cắt qua dàn/exclusion**.
**Rủi ro:** mô hình hóa hành lang cáp; cân bằng tối ưu vs runtime.

---

### Phase 3 — Tối ưu hóa bố trí (terrain-aware) (~3 tuần)
Việc:
- [ ] Pack table trên **mask địa hình** (P1): rows bám đường đồng mức / chia bậc (terrace).
- [ ] **Pitch theo độ dốc**: sườn Bắc tăng pitch tránh bóng — dùng **shading-proxy nội bộ** (đông chí) làm hàm phạt; validate cuối bằng PVsyst (P4).
- [ ] Tôn trọng setback / đường / constructability (row thẳng hàng, lối tiếp cận) + ràng buộc compliance hình học từ P2.
- [ ] Tối ưu azimuth/pitch/sắp khối bằng metaheuristic (SA/GA) — bắt đầu parametric.
- [ ] **Để mở tracker:** giữ `mount_type` trong `TableConfig`; MVP fixed-tilt, kiến trúc không chặn HSAT.

**Acceptance:** ≥ số table của lưới thủ công ở cùng ràng buộc; không vi phạm slope/proxy-shading.
**Ghi chú:** hàm mục tiêu nên tiến tới **proxy LCOE** (chi phí từ BOM/P5 ÷ sản lượng từ PVsyst), không chỉ "max table".

---

### Phase 4 — PVsyst Interface (~2 tuần) — *thay cho "tự xây shading"*
**Lý do:** đã có license PVsyst (chuẩn ngành, bankable) → **không tự mô phỏng sản lượng/bóng**; chỉ
xây cầu nối dữ liệu 2 chiều + giữ một heuristic bóng nội bộ làm proxy tối ưu.

Việc:
- [ ] `pvsyst/export_horizon.py`: từ TIN (P1) tính **đường chân trời** (azimuth/elevation) → xuất file **`.HOR`** cho far-shading PVsyst. *(Luồng chắc chắn, làm được ngay từ P1.)*
- [ ] `pvsyst/export_scene.py`: xuất hình học 3D dàn cho **near-shading** PVsyst — kiểm tra định dạng theo phiên bản (PVsyst nhận scene từ PVcase/Helios3D/SketchUp; hoặc DXF situation 2D).
- [ ] `pvsyst/import_results.py`: nhập kết quả PVsyst (PR, sản lượng riêng, loss diagram) → nạp vào datasheet (P5) & **validate** layout đã chọn.
- [ ] `shading/interrow_proxy.py` + `shading/horizon.py`: **proxy nội bộ nhẹ** (đông chí — đã có trong `autoPitch`) chỉ để **dẫn dắt tối ưu** P3; **không** thay PVsyst cho con số bankable.

**Output:** `.HOR` + scene cho PVsyst · kết quả PVsyst đã nhập gắn vào datasheet · proxy bóng cho tối ưu.
**Ghi chú quan trọng:** **không** chạy PVsyst trong vòng lặp tối ưu (GUI/thủ công) → P3 dùng proxy, chỉ vài phương án cuối validate bằng PVsyst.

---

### Phase 5 (GĐ2) — BOM chi tiết (cấp 2), Datasheet & Báo cáo tuân thủ (~2–2.5 tuần)
> Chi tiết hóa **G1.2** (khối lượng chính) thành **khối lượng chi tiết** cho bản vẽ thi công.

Việc:
- [ ] `bom/takeoff.py` (cấp 2): bóc tách module, table, **cọc theo chiều dài reveal**, thép kết cấu (kg), cáp DC/AC/MV theo gauge & length (P2\*), combiner/inverter/trạm MV, chiều dài đào rãnh/ống luồn, giao cắt đường, hàng rào chu vi, khối lượng san gạt (P1).
- [ ] `bom/datasheet.py`: datasheet per block/inverter (cấu hình string, Voc/Vmp — nối skill `solar-pv-sizing`) + **PR/sản lượng từ PVsyst** (P4).
- [ ] **Tiếp địa (Nhóm A):** sinh **mạng cọc/dây tiếp địa** (lưới theo khu, nối khung/inverter/MVS/BESS) → chiều dài dây + số cọc theo điện trở suất đất. *Nối skill `solar-grounding-lightning`.*
- [ ] **Chống sét (Nhóm A):** tính **bán kính bảo vệ** kim/cột thu sét (góc bảo vệ/quả cầu lăn) → vị trí + chiều cao cột; danh mục SPD đầu ra inverter.
- [ ] `compliance/report.py`: **báo cáo tuân thủ** — checklist phi hình học (nối đất, đo đếm, biển báo...) + nhật ký rule hình học đã kiểm (pass/fail, trích `clause_ref`). Gắn kèm thuyết minh (`thuyet-minh-nha-may-dien`).
- [ ] **Drawing register + BOM rollup (Nhóm B):** `bom/register.py` — sổ đăng ký bản vẽ (mã/tên/cấp/trạng thái) cho **cả 21 hạng mục** + **gộp khối lượng** từ các mục **Nhóm C** nạp ngược (CSV/JSON khối lượng từ công cụ điện) → một bảng tổng. App **không vẽ** Nhóm C, chỉ tổng hợp.
- [ ] Xuất **XLSX** nhiều sheet (có công thức) + **PDF**; chèn bảng/tag vào DWG.
- [ ] (Tùy chọn) **cost model thô** ($/Wp theo hạng mục) để P3 tối ưu theo proxy LCOE.

---

### Phase 6 — Round-trip Civil 3D (bản vẽ thi công) (~1.5–2 tuần)
Việc:
- [ ] Layer/blocks chuẩn (table, cọc, tuyến cáp 3D có cao độ, trạm).
- [ ] **Chu vi (Nhóm A):** sinh **hàng rào** (tuyến theo ranh khu), **vị trí cột CCTV** (góc quét bao chu vi) & **bệ trạm khí tượng** → polyline/point + tag.
- [ ] TEXT/MLEADER tag; khung tên/sheet.
- [ ] Xuất **DWG** qua ODA File Converter (hoặc giao DXF 2018 — C3D đọc trực tiếp).
- [ ] **COGO points** cho cọc để định vị thi công.

---

## 4. Milestone & thời lượng (thô, 1 dev)

### GIAI ĐOẠN 1 — giao được (thiết kế cơ sở)
| Mốc | Phase | Tích lũy |
|---|---|---|
| M1 — Parity Python + IO | G1.0 | ~2 tuần |
| M2 — Đặt thiết bị chính (sơ bộ) | +G1.1 | ~3.5 tuần |
| **M3 — Khối lượng chính + Compliance 2D + DXF 2D (★ mốc giao đầu tiên)** | +G1.2+G1.3 | ~5–6 tuần |

### GIAI ĐOẠN 2 — bản vẽ thi công (3D chi tiết)
| Mốc | Phase | Tích lũy |
|---|---|---|
| M4 — Địa hình dùng được (+ xuất `.HOR` cho PVsyst) | +P1 | ~8–9 tuần |
| M5 — Layout tối ưu (bám địa hình) | +P3 | ~11–12 tuần |
| M6 — Cáp chi tiết + PVsyst interface | +P2\*+P4 | ~14–15 tuần |
| M7 — BOM chi tiết + báo cáo tuân thủ + bản vẽ thi công | +P5+P6 | ~17–18 tuần |

> *GĐ1 là khối giao được độc lập — có thể dừng/đánh giá lại trước khi vào GĐ2.*
> *App văn bản pháp lý (§8) chạy song song như track riêng, không nằm trên đường găng này.*

---

## 5. Tiêu chuẩn áp dụng
TCVN 7447 · IEC 60364 (-7-712) · IEC 62548 (mảng PV) · IEC 60287 (ampacity) ·
IEC 60502 (cáp MV) · IEC 61724 (performance/shading) · IEC 62305/TCVN 9385 (chống sét — liên kết module nối đất).

## 6. Rủi ro chính & giảm thiểu
| Rủi ro | Giảm thiểu |
|---|---|
| CRS/đơn vị sai (mm/m, VN2000/UTM) | Bắt buộc khai báo EPSG + đơn vị ở `Site`; test với dữ liệu thật |
| Biến thể LandXML giữa các bản C3D | Viết reader khoan dung + bộ mẫu `data/samples/` |
| Độ trung thực DWG | Mặc định giao DXF 2018; DWG qua ODA là tùy chọn |
| Runtime tối ưu hóa lớn | MVP heuristic trước; metaheuristic có timeout/giới hạn |
| Lệch JS↔Python | Test hồi quy parity ở P0 |
| **Sai luật (rủi ro pháp lý)** | Engine **chỉ thực thi rule `verified`**; mọi check trích `clause_ref`; curate ở app riêng có review |
| **Định dạng PVsyst đổi theo phiên bản** | Ưu tiên `.HOR` (ổn định); scene 3D kiểm tra theo bản PVsyst đang dùng |
| **Phình phạm vi tracker / FPV** | MVP fixed-tilt mặt đất; chỉ giữ `mount_type` để mở (tracker + floating), chưa làm thuật toán; FPV (đảo phao/bathymetry/cáp động) là nhánh sau |
| **Lẫn phạm vi với hồ sơ điện (Nhóm C)** | App KHÔNG vẽ SLD/nhị thứ/SCADA/P&ID; chỉ tổng hợp khối lượng Nhóm C nạp ngược (xem §3.0) |

## 7. Glossary
- **Table / dàn**: khung đỡ nhiều module (vd 4×28).
- **Pitch**: khoảng cách tâm-tâm hai hàng theo N-S.
- **Aisle**: lối/khe giữa các cột table theo E-W.
- **GCR**: Ground Coverage Ratio = diện tích module / diện tích đất.
- **Reveal**: phần cọc nhô khỏi mặt đất (đỉnh cọc – mặt đất).
- **TIN**: Triangulated Irregular Network (bề mặt địa hình).
- **String / combiner / inverter / MV**: cấp điện DC → gom → nghịch lưu → trung thế.
- **Tracker (HSAT)**: giá đỡ xoay 1 trục ngang Bắc-Nam (chưa làm MVP, để mở).
- **FPV (floating PV)**: hệ nổi trên mặt nước — đảo phao, bathymetry (trắc dọc lòng hồ), cáp động có độ chùng theo mùa nước (nhánh mở, làm sau).
- **Nhóm A/B/C**: phân loại hạng mục bản vẽ — A = app auto-gen; B = app tổng hợp BOM/sổ bản vẽ; C = ngoài app (điện/nhị thứ), chỉ nạp khối lượng ngược (xem §3.0).
- **Drawing register**: sổ đăng ký bản vẽ (mã/tên/cấp/trạng thái) cho toàn bộ 21 hạng mục, app quản lý ở P5.
- **`.HOR`**: file đường chân trời (far-shading) PVsyst nhập được.
- **shading-proxy**: tính bóng đông chí nhẹ nội bộ, chỉ để dẫn dắt tối ưu (không thay PVsyst).
- **Rule `verified` / `draft`**: trạng thái luật; engine chỉ thực thi `verified`.

---

## 8. Track riêng — App Văn bản pháp lý (làm sau)

> **Quyết định:** hệ quản lý văn bản pháp lý (đọc PDF → soạn `document.json` → curate `rules.json`)
> được xây thành **ứng dụng/lớp ĐỘC LẬP**, **làm sau**, không thuộc đường găng của lõi thiết kế.
> App chính chỉ **tiêu thụ** đầu ra đã verify.

### 8.1 Ranh giới trách nhiệm
| App pháp lý (riêng, sau) | App thiết kế (roadmap này) |
|---|---|
| Đọc PDF QCVN/TCVN/IEC/TT | — |
| Trình đọc + bookmark/notes (đã có cho QCVN 26) | — |
| Soạn `document.json` (lớp văn bản) | Tra cứu/trích dẫn khi cần |
| **Curate `rules.json`** (con người review) | **Thực thi** rules `verified` |
| Quản lý phiên bản/hiệu lực luật | Cảnh báo theo `effective_date` |

### 8.2 Hợp đồng dữ liệu (interface contract)
- Điểm nạp: thư mục **`solar_tool/standards/`** (đã tạo) gồm `registry.json` + mỗi văn bản một `<SLUG>/`
  chứa `meta.json`, `document.json`, `rules.json`.
- Schema cố định: `standards/schema/document.schema.json` & `rules.schema.json`.
- Quy tắc: app thiết kế **chỉ đọc**; engine **chỉ thực thi** rule `status:"verified"`; mỗi rule có
  `clause_ref` trỏ về `document.json` để truy vết.
- Hiện trạng: **QCVN 26:2025/BCT** đã nạp lớp *document* (206 mục, từ `qcvn26_app/sections.json`);
  lớp *rules* còn `draft`. Văn bản kế: QCVN 06:2022/BXD (PCCC — sát layout), QCVN 25:2025/BCT, TT 05/2025/TT-BCT.

### 8.3 Vì sao tách
- Curate luật là việc **pháp lý/biên tập**, nhịp khác với phát triển thuật toán.
- Tách giúp app pháp lý **tái dùng** cho mục đích khác (tra cứu, đào tạo) ngoài kiểm tra thiết kế.
- Lõi thiết kế không bị chặn nếu rules chưa sẵn (dùng default có cờ "chưa kiểm chuẩn").
