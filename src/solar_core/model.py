"""Mô hình dữ liệu lõi — "ngôn ngữ chung" cho mọi module.

Triển khai theo docs/DATA_MODEL.md. Dùng dataclass (stdlib, không phụ thuộc nặng)
để import nhanh & test rẻ. Quy ước: toạ độ & chiều dài = mét; góc = độ; X=Đông, Y=Bắc, Z=lên.

ROADMAP: G1.0 (chốt trước khi code các phase). Xem docs/DATA_MODEL.md.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:  # numpy chỉ cần khi xử lý Surface (P1) — không bắt buộc lúc import model
    import numpy as np

# Polygon = list điểm [x, y] (CCW, không lặp đỉnh đầu/cuối). Kèm z khi 3D.
Point = tuple[float, float]
Polygon = list[Point]

MODEL_VERSION = "2.0"


# --- 1. Site & ngữ cảnh ---------------------------------------------------
@dataclass
class Site:
    name: str
    epsg: int                      # vd 32648 (UTM 48N) / mã VN2000
    source_units: str = "m"        # "m" | "mm" | "cm"
    unit_scale: float = 1.0        # hệ số quy đổi → mét
    latitude: float | None = None  # suy từ centroid nếu None
    longitude: float | None = None
    timezone: str = "Asia/Ho_Chi_Minh"
    created_at: str | None = None
    origin_offset: Point | None = None  # offset gốc toạ độ nếu dịch để hiển thị


# --- 2. Hình học vùng -----------------------------------------------------
@dataclass
class Boundary:
    id: str
    polygon: Polygon
    role: str = "boundary"


@dataclass
class Exclusion:
    id: str
    polygon: Polygon
    label: str = "EXCLUSION"       # "ROAD" | "RIVER" | "TOWER" | "HOLE" | ...
    height: float = 0.0            # chiều cao vật cản (m) — near-shading
    setback: float = 0.0           # setback riêng (m); 0 = dùng mặc định toàn cục


@dataclass
class RoadAlignment:
    id: str
    polyline: list[Point]
    width: float = 0.0             # bề rộng đường (m)
    is_cable_corridor: bool = True


# --- 3. Địa hình (P1) -----------------------------------------------------
@dataclass
class Surface:                     # TIN
    points: "np.ndarray"           # (N,3) x,y,z
    faces: "np.ndarray"            # (M,3) chỉ số đỉnh
    epsg: int = 0


@dataclass
class SlopeCell:
    x: float
    y: float
    slope_pct: float
    aspect_deg: float              # 0=N,90=E,180=S,270=W


@dataclass
class GradeableMask:
    polygons: list[Polygon] = field(default_factory=list)
    slope_limit_ew: float = 8.5
    slope_limit_ns: float = 15.0
    aspect_pref: tuple[float, float] | None = None


@dataclass
class CutFill:
    cut_m3: float = 0.0
    fill_m3: float = 0.0
    net_m3: float = 0.0
    grid_resolution: float = 0.0


# --- 4. Module & Table ----------------------------------------------------
@dataclass
class Module:
    wp: float
    length_m: float
    width_m: float
    vmp: float | None = None
    imp: float | None = None
    voc: float | None = None
    isc: float | None = None
    temp_coeff_voc: float | None = None  # %/°C


@dataclass
class TableConfig:
    rows: int                      # module dọc (slope)
    cols: int                      # module ngang (E-W)
    orient: str = "portrait"       # "portrait" | "landscape"
    gap_ew_m: float = 0.02
    gap_slope_m: float = 0.02
    tilt_deg: float = 12.0
    mount_type: str = "fixed"      # "fixed" | "tracker" | "floating"
    tracker_axis_az_deg: float | None = None


@dataclass
class Pile:
    id: str
    x: float
    y: float
    ground_z: float = 0.0
    top_z: float = 0.0
    reveal_m: float = 0.0          # top_z - ground_z


@dataclass
class Table:
    id: str
    cx: float
    cy: float
    azimuth_deg: float
    config_ref: str                # id của TableConfig dùng chung
    cz: float | None = None        # cao độ drape (P1)
    local_slope_ns: float | None = None
    local_slope_ew: float | None = None
    piles: list[Pile] = field(default_factory=list)
    cluster_id: str | None = None
    string_ids: list[str] = field(default_factory=list)


# --- 5. Điện — chuỗi & thiết bị (P2*) ------------------------------------
@dataclass
class String:
    id: str
    table_id: str
    module_count: int
    polarity_start: Point | None = None
    polarity_end: Point | None = None


@dataclass
class Combiner:
    id: str
    x: float
    y: float
    string_ids: list[str] = field(default_factory=list)
    inverter_id: str | None = None


@dataclass
class Inverter:
    id: str
    x: float
    y: float
    ac_kw: float
    kwp_dc: float = 0.0
    mppt_count: int | None = None
    type: str = "string"           # "string" | "central"
    table_ids: list[str] = field(default_factory=list)


@dataclass
class MVStation:
    id: str
    x: float
    y: float
    inverter_ids: list[str] = field(default_factory=list)


@dataclass
class CableSegment:
    id: str
    kind: str                      # "DC_STRING" | "DC_MAIN" | "AC_LV" | "MV"
    polyline: list[Point]
    length_m: float
    from_id: str
    to_id: str
    gauge_mm2: float | None = None
    voltage_drop_pct: float | None = None
    ampacity_a: float | None = None
    crossings: int = 0


# --- 6. Bóng / PVsyst (P4) -----------------------------------------------
@dataclass
class ShadingProxy:                # bóng đông chí nhẹ NỘI BỘ — chỉ dẫn dắt tối ưu
    winter_pitch_min: float = 0.0
    per_table_proxy_loss: dict[str, float] = field(default_factory=dict)


@dataclass
class HorizonProfile:              # xuất cho PVsyst far-shading (.HOR)
    azimuth_deg: list[float] = field(default_factory=list)
    elevation_deg: list[float] = field(default_factory=list)


@dataclass
class PvsystResult:                # nhập NGƯỢC từ PVsyst (số bankable)
    pr_pct: float
    specific_yield: float
    annual_shading_loss_pct: float | None = None
    loss_diagram: dict | None = None
    source_file: str = ""


# --- 7. BOM (G1.2 / P5) ---------------------------------------------------
@dataclass
class BomItem:
    code: str
    description: str
    unit: str                      # "pcs" | "m" | "kg" | "m3" | "set"
    quantity: float
    category: str                  # "PV"|"STRUCTURE"|"DC"|"AC"|"MV"|"CIVIL"|"EARTHWORK"
    note: str = ""


@dataclass
class Bom:
    items: list[BomItem] = field(default_factory=list)
    level: int = 1                 # 1 = khối lượng chính (G1.2); 2 = chi tiết (P5)
    generated_at: str | None = None


# --- 7b. Compliance (TIÊU THỤ từ app pháp lý riêng) ----------------------
@dataclass
class ComplianceRule:              # ánh xạ 1-1 với rules.schema.json
    id: str
    standard: str
    clause_ref: str
    category: str                  # "geometric" | "electrical" | "checklist"
    enforcement: str               # "hard" | "soft" | "report"
    status: str                    # engine CHỈ chạy "verified"
    applies_to: list[str] = field(default_factory=list)
    parameter: str | None = None
    operator: str | None = None
    value: Any = None
    unit: str | None = None
    condition: str | None = None


@dataclass
class ComplianceCheck:
    rule_id: str
    passed: bool
    clause_ref: str
    message: str = ""
    entity_id: str | None = None
    measured: Any = None


@dataclass
class ComplianceResult:
    checks: list[ComplianceCheck] = field(default_factory=list)
    n_pass: int = 0
    n_fail: int = 0
    unverified_defaults_used: list[str] = field(default_factory=list)
    generated_at: str | None = None


# --- 11. Nhánh mở — FPV & Drawing register (DATA_MODEL §11) ---------------
@dataclass
class Bathymetry:                  # địa hình lòng hồ (thay Surface cho FPV)
    points: "np.ndarray"
    water_level_max: float = 0.0
    water_level_min: float = 0.0


@dataclass
class FloatingIsland:              # "đảo phao" — cụm dàn nổi
    id: str
    polygon: Polygon
    table_ids: list[str] = field(default_factory=list)
    anchor_points: list[Point] = field(default_factory=list)
    cable_slack_pct: float = 0.0


@dataclass
class DrawingItem:                 # 1 dòng sổ đăng ký bản vẽ (21 hạng mục)
    code: str
    name: str
    group: str                     # "A" (app vẽ) | "B" (tổng hợp) | "C" (ngoài app)
    priority: str = "P1"           # "P0" | "P1" | "P2"
    status: str = "draft"
    standards: list[str] = field(default_factory=list)
    bom_source: str | None = None  # Nhóm C: file khối lượng nạp ngược


# --- 8. Project (gốc — lưu/mở .json) -------------------------------------
@dataclass
class Project:
    site: Site
    module: Module
    boundaries: list[Boundary] = field(default_factory=list)
    exclusions: list[Exclusion] = field(default_factory=list)
    roads: list[RoadAlignment] = field(default_factory=list)
    surface: Surface | None = None
    gradeable_mask: GradeableMask | None = None
    table_configs: dict[str, TableConfig] = field(default_factory=dict)
    tables: list[Table] = field(default_factory=list)
    strings: list[String] = field(default_factory=list)
    combiners: list[Combiner] = field(default_factory=list)
    inverters: list[Inverter] = field(default_factory=list)
    mv_stations: list[MVStation] = field(default_factory=list)
    cables: list[CableSegment] = field(default_factory=list)
    shading_proxy: ShadingProxy | None = None
    pvsyst: PvsystResult | None = None
    compliance: ComplianceResult | None = None
    bom: Bom | None = None
    # nhánh mở (FPV / sổ bản vẽ)
    floating_islands: list[FloatingIsland] = field(default_factory=list)
    bathymetry: Bathymetry | None = None
    drawing_register: list[DrawingItem] = field(default_factory=list)
    params: dict = field(default_factory=dict)
    version: str = MODEL_VERSION
