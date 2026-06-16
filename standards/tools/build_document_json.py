# -*- coding: utf-8 -*-
"""Chuyển sections.json (output của parse_*.py) → document.json đúng schema thư viện.

Tổng quát hóa pipeline đã dùng cho QCVN 26. Dùng:
    python build_document_json.py <sections.json> <out/document.json> --code "QCVN 26:2025/BCT" \
        --title "..." --issuer "Bộ Công Thương" --type QCVN --effective 2026-06-01 --pdf <name.pdf>
"""
import argparse, datetime, json, os


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("out")
    ap.add_argument("--code", required=True)
    ap.add_argument("--title", default="")
    ap.add_argument("--issuer", default="")
    ap.add_argument("--type", default="QCVN")
    ap.add_argument("--effective", default="")
    ap.add_argument("--pdf", default="")
    a = ap.parse_args()

    data = json.load(open(a.src, encoding="utf-8"))
    doc = {
        "standard": a.code,
        "title": a.title,
        "issuer": a.issuer,
        "type": a.type,
        "effective_date": a.effective,
        "source_pdf": a.pdf,
        "ingested": datetime.datetime.now().isoformat(timespec="seconds"),
        "preamble": data.get("preamble", []),
        "sections": data.get("sections", []),
    }
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    json.dump(doc, open(a.out, "w", encoding="utf-8"), ensure_ascii=False)
    n = len(doc["sections"])
    print(f"OK: {a.code} -> {a.out} ({n} sections)")


if __name__ == "__main__":
    main()
