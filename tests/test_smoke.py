"""Smoke test: mọi sub-package import được (khung không vỡ)."""

from __future__ import annotations

import importlib

import pytest

MODULES = [
    "solar_core",
    "solar_core.model",
    "solar_core.config",
    "solar_core.io.crs",
    "solar_core.io.dxf_io",
    "solar_core.io.landxml",
    "solar_core.io.geojson",
    "solar_core.io.bom_xlsx",
    "solar_core.terrain.surface",
    "solar_core.terrain.slope",
    "solar_core.terrain.drape",
    "solar_core.terrain.cutfill",
    "solar_core.shading.solar",
    "solar_core.shading.interrow_proxy",
    "solar_core.shading.horizon",
    "solar_core.layout.grid",
    "solar_core.layout.optimize",
    "solar_core.routing.placement",
    "solar_core.routing.graph",
    "solar_core.routing.cable_sizing",
    "solar_core.compliance.engine",
    "solar_core.compliance.checks_geometric",
    "solar_core.compliance.report",
    "solar_core.pvsyst.export_horizon",
    "solar_core.pvsyst.export_scene",
    "solar_core.pvsyst.import_results",
    "solar_core.bom.preliminary",
    "solar_core.bom.takeoff",
    "solar_core.bom.datasheet",
    "solar_core.bom.register",
]


@pytest.mark.parametrize("name", MODULES)
def test_import(name: str) -> None:
    importlib.import_module(name)
