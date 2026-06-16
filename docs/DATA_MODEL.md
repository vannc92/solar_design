# Data Model — Đặc tả mô hình dữ liệu lõi

> Phiên bản: 0.1 (draft) · Đây là "ngôn ngữ chung" mà mọi module (terrain, shading,
> layout, routing, bom, io) đọc/ghi. **Chốt trước khi code Phase 0.**
> Triển khai bằng `pydantic`/`dataclass`; serialize sang JSON/GeoJSON cho UI & lưu project.

## 0. Quy ước chung
- **Đơn vị**: tất cả tọa độ & chiều dài theo **mét**; góc theo **độ**; công suất **Wp/kW**;
  diện tích **m²** (hiển thị ha = m²/10000). Khai báo đơn vị nguồn ở `Site`.
- **CRS**: lưu **EPSG code** (vd VN2000 zone hoặc UTM). Mọi hình học ở CRS chiếu (mét).
  Lat/long chỉ dùng cho `pvlib` (suy ra từ centroid + EPSG qua pyproj).
- **Trục**: X = Đông (+E), Y = Bắc (+N), Z = cao độ (+lên). Azimuth 0° = hàng chạy
  Đông–Tây, tấm quay Nam (khớp tool hiện tại); azimuth dương = xoay theo chiều kim đồng hồ.
- **ID**: mỗi thực thể có `id: str` duy nhất (vd `T0001`, `INV03`, `CBL-DC-012`).
- **Polygon**: list `[ [x,y], ... ]` (CCW, không lặp đỉnh đầu/cuối). Có thể kèm `z` khi 3D.

---

## 1. Site & ngữ cảnh

```python
class Site:
    name: str
    epsg: int                 # vd 32648 (UTM 48N) / mã VN2000
    source_units: str         # "m" | "mm" | "cm" — đơn vị file gốc
    unit_scale: float         # hệ số quy đổi → mét (vd mm→0.001)
    latitude: float | None    # suy từ centroid nếu None
    longitude: float | None
    timezone: str             # vd "Asia/Ho_Chi_Minh"
    created_at: str
```

## 2. Hình học vùng

```python
class Boundary:
    id: str
    polygon: list[Point]      # ranh đặt được (1 lô)
    role: str = "boundary"

class Exclusion:
    id: str
    polygon: list[Point]
    label: str                # "ROAD" | "RIVER" | "TOWER" | "HOLE" | ...
    height: float = 0.0       # chiều cao vật cản (m) — cho near-shading
    setback: float = 0.0      # setback riêng (m); 0 = dùng mặc định toàn cục

class RoadAlignment:           # từ LandXML Alignment — hành lang cáp/đường thi công
    id: str
    polyline: list[Point]
    width: float               # bề rộng đường (m)
    is_cable_corridor: bool = True
```

## 3. Địa hình (Phase 1)

```python
class Surface:                 # TIN
    points: np.ndarray         # (N,3) x,y,z
    faces: np.ndarray          # (M,3) chỉ số đỉnh tam giác
    epsg: int
    # tiện ích: interpolate_z(x,y), slope_at(x,y), aspect_at(x,y)

class SlopeCell:               # ô raster slope/aspect (để vẽ & lọc mask)
    x: float; y: float
    slope_pct: float
    aspect_deg: float          # 0=N,90=E,180=S,270=W

class GradeableMask:
    polygons: list[list[Point]]   # vùng khả dụng sau lọc slope/aspect
    slope_limit_ew: float
    slope_limit_ns: float
    aspect_pref: tuple[float,float] | None   # khoảng hướng ưu tiên

class CutFill:
    cut_m3: float
    fill_m3: float
    net_m3: float
    grid_resolution: float
```

## 4. Module & Table (dàn)

```python
class Module:
    wp: float                  # 720
    length_m: float            # 2.384
    width_m: float             # 1.303
    vmp: float | None; imp: float | None
    voc: float | None; isc: float | None
    temp_coeff_voc: float | None   # %/°C — cho sizing/shading

class TableConfig:
    rows: int                  # module dọc (slope), vd 4
    cols: int                  # module ngang (E-W), vd 28
    orient: str                # "portrait" | "landscape"
    gap_ew_m: float            # khe ngang giữa tấm
    gap_slope_m: float         # khe dọc theo mái
    tilt_deg: float
    mount_type: str = "fixed"  # "fixed" | "tracker" | "floating" — để mở HSAT/FPV; MVP chỉ "fixed"
    tracker_axis_az_deg: float | None = None  # nếu tracker: trục (thường ~0 = N-S)
    # nếu floating (FPV): xem FloatingIsland/Bathymetry §11 (nhánh mở, làm sau)
    # dẫn xuất: w_m, h_proj_m, h_slant_m, modules = rows*cols

class Pile:                    # cọc đỡ (cho địa hình & BOM)
    id: str
    x: float; y: float
    ground_z: float
    top_z: float
    reveal_m: float            # top_z - ground_z

class Table:
    id: str
    cx: float; cy: float       # tâm (CRS mét)
    cz: float | None           # cao độ drape (Phase 1)
    azimuth_deg: float
    config_ref: str            # id của TableConfig dùng chung
    local_slope_ns: float | None
    local_slope_ew: float | None
    piles: list[Pile] = []
    cluster_id: str | None     # gán inverter/combiner
    string_ids: list[str] = []
```

## 5. Điện — chuỗi & thiết bị (Phase 2)

```python
class String:
    id: str
    table_id: str
    module_count: int          # tấm/string (từ sizing)
    polarity_start: Point      # điểm đấu + (để routing home-run)
    polarity_end: Point        # điểm đấu –

class Combiner:                # combiner box / recombiner (central inverter)
    id: str
    x: float; y: float
    string_ids: list[str]
    inverter_id: str | None

class Inverter:
    id: str
    x: float; y: float
    ac_kw: float               # rating AC
    mppt_count: int | None
    type: str                  # "string" | "central"
    table_ids: list[str]       # dàn thuộc inverter
    kwp_dc: float              # DC gắn (kiểm tra DC/AC ratio)

class MVStation:               # trạm MV / skid
    id: str
    x: float; y: float
    inverter_ids: list[str]

class CableSegment:
    id: str
    kind: str                  # "DC_STRING" | "DC_MAIN" | "AC_LV" | "MV"
    polyline: list[Point]      # tuyến (có thể kèm z)
    length_m: float
    from_id: str; to_id: str   # node nguồn/đích
    gauge_mm2: float | None    # tiết diện chọn
    voltage_drop_pct: float | None
    ampacity_a: float | None
    crossings: int = 0         # số giao cắt đường → ống luồn/HDD
```

## 6. Bóng / PVsyst (Phase 4)

```python
class ShadingProxy:                  # bóng đông chí nhẹ NỘI BỘ — chỉ dẫn dắt tối ưu
    winter_pitch_min: float
    per_table_proxy_loss: dict[str, float]
    # KHÔNG dùng làm số bankable — số chính thức lấy từ PvsystResult

class HorizonProfile:                # xuất cho PVsyst far-shading (.HOR)
    azimuth_deg: list[float]
    elevation_deg: list[float]

class PvsystResult:                  # nhập NGƯỢC từ PVsyst (số bankable)
    pr_pct: float                    # Performance Ratio
    specific_yield: float            # kWh/kWp/năm
    annual_shading_loss_pct: float | None
    loss_diagram: dict | None
    source_file: str                 # .VC?/PDF/CSV xuất từ PVsyst
```

## 7. BOM (Phase 5)

```python
class BomItem:
    code: str
    description: str
    unit: str                  # "pcs" | "m" | "kg" | "m3" | "set"
    quantity: float
    category: str              # "PV" | "STRUCTURE" | "DC" | "AC" | "MV" | "CIVIL" | "EARTHWORK"
    note: str = ""

class Bom:
    items: list[BomItem]
    generated_at: str
```

## 7b. Compliance (TIÊU THỤ từ app pháp lý riêng — xem ROADMAP §8)

> App thiết kế **không soạn luật**. `ComplianceRule` được nạp từ `standards/<SLUG>/rules.json`
> (chỉ rule `status:"verified"` mới thực thi). `ComplianceResult` là kết quả engine kiểm.

```python
class ComplianceRule:                # ánh xạ 1-1 với rules.schema.json (lớp ngoài)
    id: str
    standard: str                    # "QCVN 26:2025/BCT"
    clause_ref: str                  # id điều khoản trong document.json (truy vết)
    category: str                    # "geometric" | "electrical" | "checklist"
    applies_to: list[str]
    parameter: str | None
    operator: str | None             # ">=", "<=", "exists", ...
    value: object | None
    unit: str | None
    condition: str | None
    enforcement: str                 # "hard" | "soft" | "report"
    status: str                      # engine CHỈ chạy "verified"

class ComplianceCheck:
    rule_id: str
    entity_id: str | None            # thực thể bị kiểm (table/road/station...)
    passed: bool
    measured: object | None          # giá trị đo được
    clause_ref: str                  # để hiển thị "xem điều khoản"
    message: str

class ComplianceResult:
    checks: list[ComplianceCheck]
    n_pass: int; n_fail: int
    unverified_defaults_used: list[str]   # rule chưa verified → dùng default (gắn cờ)
    generated_at: str
```

## 8. Project (gốc — lưu/mở .json)

```python
class Project:
    site: Site
    boundaries: list[Boundary]
    exclusions: list[Exclusion]
    roads: list[RoadAlignment]
    surface: Surface | None
    gradeable_mask: GradeableMask | None
    module: Module
    table_configs: dict[str, TableConfig]
    tables: list[Table]
    strings: list[String]
    combiners: list[Combiner]
    inverters: list[Inverter]
    mv_stations: list[MVStation]
    cables: list[CableSegment]
    shading_proxy: ShadingProxy | None   # nội bộ (tối ưu)
    pvsyst: PvsystResult | None          # số bankable nhập từ PVsyst
    compliance: ComplianceResult | None  # kết quả engine (rules ngoài)
    bom: Bom | None
    params: dict                # tham số UI (pitch, aisle, setback, ...)
    version: str = "2.0"
```

---

## 9. Quy tắc serialize
- `Project` ↔ JSON: số làm tròn 3 chữ số thập phân (toạ độ mét) để file gọn.
- Hình học cũng xuất được **GeoJSON FeatureCollection** cho UI (mỗi entity = 1 Feature,
  thuộc tính trong `properties`, `id` giữ nguyên).
- `np.ndarray` (Surface) lưu riêng dạng nén (vd `.npz`) hoặc tham chiếu file LandXML gốc —
  **không nhồi vào JSON chính**.
- Tương thích ngược: giữ reader cho project v1.x (tool HTML) → map sang model mới.

## 10. Bất biến (invariants) cần test
1. Mọi `Table.cluster_id` trỏ tới `Inverter`/`Combiner` tồn tại.
2. Tổng `kwp_dc` mỗi `Inverter` = Σ(table.modules × module.wp); DC/AC ratio trong ngưỡng.
3. `CableSegment.length_m` = chiều dài hình học polyline (± ε).
4. Không `Table`/`CableSegment` nằm trong `Exclusion` (trừ HOLE đã xử lý).
5. `Pile.reveal_m` trong [reveal_min, reveal_max] cấu hình kết cấu.
6. Đơn vị: mọi length ở mét sau khi nhân `Site.unit_scale`.

---

## 11. Nhánh mở — FPV & Drawing register (làm sau; xem ROADMAP §3.0, §1.3)

> Chưa thuộc MVP. Khai báo trước để kiến trúc không chặn; **chỉ thêm khi có dự án nổi / cần sổ bản vẽ**.

```python
class Bathymetry:                 # địa hình lòng hồ (thay Surface cho FPV)
    points: np.ndarray            # (N,3) x,y,depth
    water_level_max: float        # cao trình nước cao nhất (mùa lũ)
    water_level_min: float        # thấp nhất (mùa kiệt)

class FloatingIsland:             # "đảo phao" — cụm dàn nổi hình chữ nhật
    id: str
    polygon: list[Point]          # ranh đảo phao
    table_ids: list[str]
    anchor_points: list[Point]    # điểm neo (mooring)
    cable_slack_pct: float        # độ chùng cáp động theo biên độ mực nước

class DrawingItem:                # 1 dòng trong sổ đăng ký bản vẽ (21 hạng mục)
    code: str                     # mã bản vẽ
    name: str
    group: str                    # "A" (app vẽ) | "B" (tổng hợp) | "C" (ngoài app)
    priority: str                 # "P0" | "P1" | "P2"
    status: str                   # "draft" | "issued" | ...
    standards: list[str]          # tiêu chuẩn áp dụng
    bom_source: str | None        # với Nhóm C: file khối lượng nạp ngược (CSV/JSON)
```
> `Project` (§8) có thể thêm `floating_islands`, `bathymetry`, `drawing_register: list[DrawingItem]` khi kích hoạt nhánh này. Nhóm C: app **không vẽ**, chỉ đọc `bom_source` để gộp BOM.
