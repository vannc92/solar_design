"""Engine tuan thu (tieu thu rules).

Nap standards/registry.json + <SLUG>/rules.json; CHI thuc thi rule status='verified'; canh bao effective_date. KHONG soan luat.

ROADMAP: G1.3 (xuyen suot). Xem docs/ROADMAP.md & docs/DATA_MODEL.md.
Trang thai: STUB -- khung chuyen nghiep, chua hien thuc.
"""

from __future__ import annotations


def load_rules(standards_dir: str) -> list:
    """Nap & loc rule verified tu thu vien standards."""
    raise NotImplementedError("G1.3")


def run_checks(project, rules) -> object:
    """Chay kiem tra -> ComplianceResult."""
    raise NotImplementedError("G1.3")
