# IO & Exchange — Đặc tả trao đổi file với Civil 3D

> Phiên bản: 0.1 (draft) · Chiến lược tích hợp: **trao đổi file** (không plugin native).
> Vào: **LandXML** (địa hình/ranh/đường) + **DXF** (ranh 2D legacy).
> Ra: **DXF/DWG** (bản vẽ thi công) + **XLSX/CSV** (BOM) + **PDF** (datasheet).

---

## 1. Nguyên tắc tọa độ & đơn vị
- File Civil 3D thường ở **CRS chiếu** (VN2000 theo kinh tuyến trục, hoặc UTM) — đơn vị **mét**.
- DXF cũ có thể ở **mm** → đọc `$INSUNITS` (4=mm,5=cm,6=m) hoặc cho người dùng chọn (đã có ở UI v1.2).
- Lưu `Site.epsg` + `unit_scale`. **Không tự ý dịch gốc tọa độ**: giữ nguyên toạ độ thật để
  round-trip về Civil 3D khớp vị trí (chỉ dịch khi hiển thị nếu toạ độ quá lớn gây mất chính xác float — khi đó lưu offset).

---

## 2. NHẬP — LandXML (chính)

Đọc các phần tử (namespace `http://www.landxml.org/schema/LandXML-1.2`):

| Phần tử LandXML | Map sang model | Ghi chú |
|---|---|---|
| `<Surface>/<Definition>/<Pnts>` | `Surface.points (N,3)` | mỗi `<P id=..>` = "x y z" (chú ý thứ tự **Bắc Đông Cao** = y x z trong LandXML!) |
| `<Surface>/<Definition>/<Faces>` | `Surface.faces (M,3)` | mỗi `<F>` = 3 chỉ số đỉnh |
| `<Parcels>/<Parcel>/<CoordGeom>` | `Boundary.polygon` | ranh lô; nhiều parcel → nhiều `Boundary` |
| `<Alignments>/<Alignment>/<CoordGeom>` | `RoadAlignment.polyline` | đường — hành lang cáp; `Line`+`Curve` → rời rạc hóa cung |
| `<CgPoints>/<CgPoint>` | mốc/điểm tham chiếu | tùy chọn |

**Lưu ý quan trọng:**
- LandXML để toạ độ theo **Northing Easting (Y X)** — phải hoán đổi sang (X, Y) nội bộ.
- `<Curve>` trong CoordGeom: rời rạc hóa theo sagitta/độ phân giải cấu hình.
- Surface lớn (hàng triệu điểm): cho phép **decimate** (lưới hóa đều) khi import để giảm tải.
- Nếu không có Surface trong LandXML, chấp nhận **DEM GeoTIFF** (rasterio) làm nguồn cao độ thay thế.

---

## 3. NHẬP — DXF (legacy/ranh 2D)
Giữ tương thích tool hiện tại:
- Đọc `LWPOLYLINE`/`POLYLINE` (≥3 đỉnh) theo **layer** → gán vai trò (Ranh / Loại trừ / Bỏ qua).
- Đọc `$INSUNITS` để quy đổi đơn vị.
- Cảnh báo `bulge` (cạnh cong) — rời rạc hóa hoặc báo người dùng.
- (Mới) đọc `3DFACE`/`POLYFACE MESH` nếu có → Surface thô.

---

## 4. XUẤT — DXF/DWG (bản vẽ thi công)

### 4.1 Quy ước LAYER (chuẩn đặt tên)
| Layer | Màu (ACI) | Nội dung | Entity |
|---|---|---|---|
| `PV-BOUNDARY` | 5 (blue) | ranh lô | LWPOLYLINE |
| `PV-EXCLUSION` | 1 (red) | vùng loại trừ | LWPOLYLINE (dashed) |
| `PV-USABLE` | 3 (green) | mask khả dụng | LWPOLYLINE |
| `PV-TABLE` | 40 | dàn pin (fallback) | LWPOLYLINE (đóng) hoặc INSERT block |
| `PV-TABLE-INV01..` | palette | dàn theo inverter | như trên |
| `PV-PILE` | 7 | cọc | POINT / COGO |
| `PV-CABLE-DC` | 2 (yellow) | cáp DC | LWPOLYLINE (có elevation) |
| `PV-CABLE-AC` | 4 (cyan) | cáp AC LV | LWPOLYLINE |
| `PV-CABLE-MV` | 6 (magenta) | cáp MV | LWPOLYLINE |
| `PV-INVERTER` | 30 | inverter/combiner | INSERT block |
| `PV-MV-STATION` | 1 | trạm MV | INSERT block |
| `PV-TEXT` | 7 | nhãn/tag | TEXT / MTEXT / MLEADER |
| `PV-GRID` | 8 (gray) | lưới phụ trợ | LINE |

### 4.2 Khối (BLOCK) — giảm dung lượng & dễ sửa
- Định nghĩa **BLOCK** `TABLE_RxC` cho dàn (thay vì 4 LINE rời mỗi dàn) → `INSERT` với
  toạ độ + góc azimuth. Hàng nghìn dàn nhẹ hơn nhiều.
- Block `INVERTER`, `MV_STATION`, `PILE` có **attribute** (id, kWp, string count) để bóc tách.
- Phiên bản DXF mục tiêu: **AC2018 (R2018)** qua ezdxf; Civil 3D đọc DXF trực tiếp.

### 4.3 3D cho thi công
- Cáp xuất **polyline 3D** (có Z theo địa hình + độ sâu chôn) — quan trọng cho profile/đào rãnh.
- Cọc xuất **COGO points** (id, Z đỉnh) để định vị ngoài hiện trường.
- Dàn có thể drape theo surface (Z tâm) cho mô hình 3D.

### 4.4 DWG (tùy chọn)
- ezdxf ghi **DXF**; chuyển **DWG** bằng **ODA File Converter** (CLI) trong bước đóng gói.
- Mặc định **giao DXF 2018** — Civil 3D mở/đính kèm trực tiếp, đủ cho hầu hết quy trình.

---

## 4b. TRAO ĐỔI — PVsyst (đã có license)

Không tự mô phỏng — chỉ cầu nối dữ liệu:
- **Xuất far-shading:** tính đường chân trời từ TIN → file **`.HOR`** (cặp azimuth/elevation) PVsyst nhập trực tiếp. Luồng ổn định, ưu tiên.
- **Xuất near-shading scene:** hình học 3D dàn → định dạng PVsyst nhận (PVcase/Helios3D/SketchUp tùy phiên bản; hoặc DXF *situation* 2D hỗ trợ đặt vật thể). **Kiểm tra định dạng theo bản PVsyst đang dùng.**
- **Nhập kết quả:** đọc PR / sản lượng riêng / loss diagram từ output PVsyst (CSV/PDF) → `PvsystResult` → nạp datasheet (P5) + validate layout.
- **Lưu ý:** PVsyst là GUI/thủ công → **không** đặt trong vòng lặp tối ưu; chỉ validate vài phương án cuối.

## 4c. NẠP — Luật tuân thủ (từ app pháp lý RIÊNG)

App thiết kế **chỉ đọc**, không soạn luật (xem ROADMAP §8):
- Điểm nạp: `solar_tool/standards/` — `registry.json` + mỗi văn bản `<SLUG>/{meta,document,rules}.json`.
- Schema: `standards/schema/{document,rules}.schema.json` (validate bằng `jsonschema` khi nạp).
- Engine `compliance/` **chỉ thực thi** rule `status:"verified"`; rule `draft` bị bỏ qua (ghi log).
- Mỗi check giữ `clause_ref` → UI hiển thị "xem điều khoản" mở đúng mục trong `document.json`.
- Cảnh báo hiệu lực: so `effective_date` của rule với ngày dự án.

## 5. XUẤT — BOM (XLSX/CSV)
- **XLSX nhiều sheet** (openpyxl): `Tổng hợp` · `PV & Kết cấu` · `Cáp DC/AC/MV` (cable schedule) ·
  `Civil/Earthwork` · `Datasheet inverter`. Có **công thức** (SUM, đơn giá để ra thành tiền nếu cần).
- Cable schedule: id, kind, from→to, length, gauge, Vdrop%, ampacity, crossings.
- CSV phẳng cho phần mềm khác (giữ BOM-CSV như tool hiện tại).

## 6. XUẤT — Datasheet (PDF)
- Per block/inverter: cấu hình string (module/string, Voc lạnh, Vmp, DC/AC ratio — nối skill
  `solar-pv-sizing`), tổn thất (bóng từ P4, cáp từ P2), toạ độ trạm.
- Trang tổng: công suất DC/AC, GCR, mật độ kWp/ha, diện tích, khối lượng san gạt.

---

## 7. Quy tắc ROUND-TRIP
1. **Giữ nguyên CRS/đơn vị** vào–ra để vị trí khớp tuyệt đối khi import lại C3D.
2. Mọi entity xuất mang **id** (qua block attribute hoặc XDATA) để đồng bộ ngược.
3. Khi tái nhập DXF đã chỉnh tay từ C3D: đọc id để cập nhật model (diff thay vì ghi đè).
4. Lưu **offset gốc toạ độ** (nếu có dịch để hiển thị) trong `Site` để hoàn nguyên khi xuất.

## 8. Bộ dữ liệu mẫu (`data/samples/`) cần chuẩn bị
- [ ] 1 LandXML có Surface + Parcel + Alignment (dự án thật, đã ẩn danh).
- [ ] 1 DXF ranh đa layer (mm) — test quy đổi đơn vị.
- [ ] 1 DEM GeoTIFF nhỏ — test nhánh raster.
- [ ] Kết quả Civil 3D Surface Analysis (slope) để **đối chiếu** Phase 1.

## 9. Thư viện & lệnh tham khảo
- `ezdxf`: `doc = ezdxf.new("R2018")`, `msp.add_lwpolyline(...)`, `doc.blocks.new(...)`, `msp.add_blockref(...)`.
- `pyproj`: `Transformer.from_crs(epsg_proj, 4326)` để ra lat/long cho pvlib.
- LandXML: parse bằng `xml.etree.ElementTree` (giữ namespace) — không cần lib nặng.
- ODA File Converter: chạy CLI batch `DXF → DWG` ở bước đóng gói.
