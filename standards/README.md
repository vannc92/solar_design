# Thư viện Tiêu chuẩn / Quy chuẩn / Quy định (Standards Library)

Nơi nạp các văn bản cần tuân thủ (QCVN, TCVN, IEC, Thông tư...) để app dùng cho
**module Compliance**. Thiết kế tách **2 lớp dữ liệu** — đây là điểm cốt lõi.

## 1. Hai lớp dữ liệu (đừng trộn lẫn)

| Lớp | File | Dạng | Dùng để |
|---|---|---|---|
| **Document** (văn bản) | `document.json` | Cây mục có `paras` (văn xuôi) | **Đọc/tra cứu** — engineer bấm vào ràng buộc → xem đúng điều khoản. Là *nguồn trích dẫn*. |
| **Rules** (luật) | `rules.json` | Tham số định lượng máy thực thi | **Engine kiểm tra** — bơm ràng buộc hình học vào layout/routing + sinh checklist. |

> `sections.json` bạn đã làm cho QCVN 26 = **lớp Document**. Nó nạp thẳng vào được.
> Nhưng nó **không** phải lớp Rules — luật phải *trích xuất* từ văn bản (có người review),
> mỗi luật **trỏ ngược** về `clause_ref` (id điều khoản) để truy vết.

## 2. Cấu trúc thư mục

```
standards/
├─ README.md                    # file này
├─ registry.json                # manifest: liệt kê mọi văn bản + metadata
├─ schema/
│  ├─ document.schema.json      # JSON Schema cho lớp Document
│  └─ rules.schema.json         # JSON Schema cho lớp Rules
├─ tools/
│  └─ build_document_json.py    # chuyển sections.json → document.json (tổng quát hóa pipeline của bạn)
└─ <SLUG>/                      # mỗi văn bản 1 thư mục, vd QCVN_26_2025_BCT
   ├─ meta.json                 # metadata văn bản
   ├─ document.json             # lớp Document (đã nạp)
   ├─ rules.json                # lớp Rules (curated)
   └─ source/                   # PDF gốc + extracted_text (provenance, tùy chọn)
```

## 3. Quy trình nạp một văn bản mới (đề xuất)

```
(1) Thả PDF vào <SLUG>/source/
(2) Trích text:   pdf → extracted_text.txt   (pdfplumber/pymupdf)
(3) Parse:        parse_*.py → sections.json  (như bạn đã làm cho QCVN 26)
(4) Chuẩn hóa:    tools/build_document_json.py → document.json  (bọc metadata + đúng schema)
(5) Trích luật:   con người soạn rules.json   (mỗi rule có clause_ref trỏ về document.json)
(6) Đăng ký:      thêm 1 mục vào registry.json
```

Bước (1)–(4) **tự động** và tái dùng được pipeline hiện có. Bước (5) là **human-in-the-loop**
(không tự động hóa mù — sai số luật là rủi ro pháp lý); engine chỉ thực thi luật `status: "verified"`.

## 4. Cách app nạp dữ liệu (runtime)

- App đọc **`registry.json`** trước → biết có những văn bản nào (code, hiệu lực, trạng thái).
- **Lazy-load**: chỉ tải `document.json`/`rules.json` của văn bản khi cần (file lớn — QCVN 26 ~1MB).
- **Tra cứu**: build search index từ `paras` (như app QCVN 26 của bạn đang làm trong trình duyệt).
- **Liên kết**: mỗi rule áp vào thiết kế hiển thị kèm **nút "Xem điều khoản"** → mở đúng `clause_ref`
  trong document.json. Đây là yêu cầu bắt buộc của công cụ tuân thủ: **mọi ràng buộc đều truy vết được**.
- **Phiên bản & hiệu lực**: registry/rules có `effective_date` + `version` → app cảnh báo nếu dự án
  dùng luật đã/ chưa hiệu lực (vd QCVN 26 hiệu lực 01/6/2026; TT05 có thông tư sửa đổi).

## 5. Trạng thái hiện tại

| Văn bản | Document | Rules | Ghi chú |
|---|---|---|---|
| **QCVN 26:2025/BCT** (Hệ thống lưới điện) | ✅ đã nạp (từ `sections.json`) | 🟡 draft (chờ trích xuất) | Phần MV/HV, trạm, đấu nối |
| QCVN 06:2022/BXD (An toàn cháy) | ⬜ chưa | ⬜ | PCCC: đường xe chữa cháy, khoảng cách trạm/BESS |
| QCVN 25:2025/BCT (An toàn điện) | ⬜ chưa | ⬜ | Nối đất, khoảng cách an toàn |
| TT 05/2025/TT-BCT (Grid code) | ⬜ chưa | ⬜ | Đấu nối, đo đếm, chất lượng điện |

> Trả lời trực tiếp: **QCVN 26 bạn đã làm nạp vào được** — đã chuyển `sections.json` thành
> `QCVN_26_2025_BCT/document.json` đúng schema (xem registry). Lớp **Rules** của nó còn là *draft*:
> cần một lượt trích xuất con số định lượng từ điều khoản → mình có thể làm tiếp.
