# data/samples/ — Bộ dữ liệu mẫu kiểm thử

Chuẩn bị (ẩn danh từ dự án thật) để test I/O & các phase (xem docs/IO_EXCHANGE.md §8):

- [ ] `boundary_mm.dxf` — ranh đa layer đơn vị **mm** (test quy đổi `$INSUNITS`).
- [ ] `site.landxml` — có **Surface + Parcel + Alignment** (test G1.0 + P1).
- [ ] `dem_small.tif` — DEM GeoTIFF nhỏ (test nhánh raster P1).
- [ ] `c3d_slope_ref.*` — kết quả Civil 3D Surface Analysis để **đối chiếu** P1.

> File nặng (.dwg/.tif/.las) bị `.gitignore` bỏ qua — chỉ commit README + .gitkeep.
