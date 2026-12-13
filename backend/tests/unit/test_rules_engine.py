"""Tests for the deterministic rule engine."""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from app.domain.models import EngineStatus, Profile
from app.domain.rules import evaluate, load_rules_from_dir

ROOT = Path(__file__).resolve().parents[2]
RULES_DIR = ROOT / "data" / "rules" / "v1"
FIXTURES = ROOT / "tests" / "fixtures" / "profiles.json"


def _load_cases():
    with FIXTURES.open("r", encoding="utf-8") as fh:
        return json.load(fh)["profiles"]


@pytest.fixture(scope="module")
def rules():
    return load_rules_from_dir(RULES_DIR)


@pytest.fixture(scope="module")
def cases():
    return _load_cases()


def _to_profile(data: dict) -> Profile:
    return Profile(**data)


@pytest.mark.parametrize("case", _load_cases(), ids=lambda c: c["name"])
def test_expected_rules_fire(rules, case):
    profile = _to_profile(case["profile"])
    result = evaluate(rules, profile.facts())
    fired = [t.rule_id for t in result.trace if t.fired]
    for expected_id in case["expected_rule_ids_fired"]:
        assert expected_id in fired, (
            f"Expected {expected_id} to fire for {case['name']}; got {fired}"
        )
    assert len(result.allowed_intervention_ids) >= case["expected_min_allowed"]


def test_determinism(rules, cases):
    profile = _to_profile(cases[2]["profile"])
    facts = profile.facts()
    results = [evaluate(rules, facts) for _ in range(100)]
    for r in results:
        assert r.to_dict() == results[0].to_dict()


def test_no_rules_fired_status(rules):
    profile = Profile(
        profile_id="p1", age=22, family_history=(),
        physical_activity="high", diet_pattern="good",
        tobacco="never", sleep_quality="good", barriers=(),
    )
    result = evaluate(rules, profile.facts())
    assert result.engine_status == EngineStatus.NO_RULES_FIRED
    assert result.allowed_intervention_ids == ()


def test_trace_contains_rule_versions(rules, cases):
    profile = _to_profile(cases[3]["profile"])
    result = evaluate(rules, profile.facts())
    for t in result.trace:
        assert t.rule_version


def test_allowed_interventions_have_no_duplicates(rules, cases):
    for case in cases:
        profile = _to_profile(case["profile"])
        result = evaluate(rules, profile.facts())
        assert len(result.allowed_intervention_ids) == len(set(result.allowed_intervention_ids))


def test_domain_has_no_infra_imports():
    import ast
    import app.domain as pkg
    root = Path(pkg.__file__).parent
    forbidden = ("boto3", "fastapi", "requests", "botocore", "starlette")
    for py in root.rglob("*.py"):
        tree = ast.parse(py.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    assert not alias.name.startswith(forbidden), f"{py}: {alias.name}"
            elif isinstance(node, ast.ImportFrom):
                mod = node.module or ""
                assert not mod.startswith(forbidden), f"{py}: {mod}"
