# ui/ — Front-end

Giữ UI HTML hiện tại làm front-end (mở rộng dần). Tool 2D đang chạy là
`../solar_layout_tool.html` (v1.2). Khi nối backend (G1.0, FastAPI ở
`src/solar_core/api/app.py`), UI sẽ gọi REST `/layout`.

Kế hoạch: chuyển/đặt bản UI làm việc vào thư mục này, phục vụ tĩnh qua
`launch.json` (config `solar-static`, port 8777) hoặc qua API.
