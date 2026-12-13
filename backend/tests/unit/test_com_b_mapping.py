"""Tests for COM-B mapping and intervention selection."""
from __future__ import annotations

from pathlib import Path

import pytest

from app.domain.behavior import load_barriers, select_intervention
from app.domain.catalog import load_catalog

ROOT = Path(__file__).resolve().parents[2]
CATALOG = ROOT / "data" / "catalog" / "interventions.yaml"
BARRIERS = ROOT / "data" / "catalog" / "barriers.yaml"


@pytest.fixture(scope="module")
def catalog():
    return load_catalog(CATALOG)


@pytest.fixture(scope="module")
def barriers():
    return load_barriers(BARRIERS)


def test_catalog_loads(catalog):
    assert len(catalog) >= 8
    for iid, i in catalog.items():
        assert i.type in {"education", "micro_action"}
        assert i.duration_min > 0


def test_barriers_load(barriers):
    assert "no_time" in barriers
    assert barriers["no_time"].com_b == "opportunity_physical"


def test_selects_matching_intervention(catalog, barriers):
    allowed = ("ACT-BP-MEASURE-01", "EDU-BP-AWARENESS-01")
    result = select_intervention(("no_time",), allowed, catalog, barriers)
    assert result is not None
    assert result.intervention_id in allowed
    assert result.barrier_code == "no_time"


def test_falls_back_to_first_allowed(catalog, barriers):
    allowed = ("EDU-BP-AWARENESS-01",)
    result = select_intervention(("unknown_barrier",), allowed, catalog, barriers)
    assert result is not None
    assert result.intervention_id == "EDU-BP-AWARENESS-01"
    assert result.barrier_code == "fallback"


def test_returns_none_on_empty_allowed(catalog, barriers):
    result = select_intervention(("no_time",), (), catalog, barriers)
    assert result is None


def test_selection_is_deterministic(catalog, barriers):
    allowed = ("ACT-WALK-10MIN-01", "EDU-ACTIVITY-BASICS-01")
    results = [select_intervention(("low_motivation",), allowed, catalog, barriers) for _ in range(50)]
    for r in results:
        assert r.intervention_id == results[0].intervention_id
