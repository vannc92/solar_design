"""Fixtures dùng chung cho test."""
from __future__ import annotations

import pytest

from solar_core import model


@pytest.fixture
def demo_module() -> model.Module:
    return model.Module(wp=720, length_m=2.384, width_m=1.303)


@pytest.fixture
def demo_project(demo_module: model.Module) -> model.Project:
    site = model.Site(name="Demo", epsg=32648)
    proj = model.Project(site=site, module=demo_module)
    proj.boundaries.append(
        model.Boundary(id="B1", polygon=[(0, 0), (100, 0), (100, 80), (0, 80)])
    )
    proj.table_configs["TC1"] = model.TableConfig(rows=4, cols=28, tilt_deg=12)
    return proj
