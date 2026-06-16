"""Test khung cho mô hình dữ liệu (G1.0)."""

from __future__ import annotations

from solar_core import __version__, model


def test_version() -> None:
    assert __version__


def test_project_roundtrip(demo_project: model.Project) -> None:
    p = demo_project
    assert p.site.epsg == 32648
    assert p.module.wp == 720
    assert len(p.boundaries) == 1
    assert "TC1" in p.table_configs
    assert p.version == model.MODEL_VERSION


def test_defaults_open_for_floating() -> None:
    # mount_type để mở cho tracker & FPV (nhánh mở)
    tc = model.TableConfig(rows=2, cols=28, mount_type="floating")
    assert tc.mount_type == "floating"


def test_drawing_item_groups() -> None:
    item = model.DrawingItem(code="DWG-10", name="Layout mang pin", group="A", priority="P1")
    assert item.group == "A"
    assert item.status == "draft"
