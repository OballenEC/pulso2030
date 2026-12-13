"""Load and validate rule sets from YAML files."""
from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

from app.domain.models import (
    Condition,
    Finding,
    Rule,
    RuleSource,
    RuleThen,
    Severity,
)


class RuleValidationError(ValueError):
    """Raised when a rule file is malformed."""


SUPPORTED_OPS = {"eq", "ne", "gt", "gte", "lt", "lte", "in", "contains", "exists"}


def _parse_condition(raw: Any) -> Condition:
    if not isinstance(raw, dict):
        raise RuleValidationError(f"Condition must be a dict, got {type(raw).__name__}")
    for key in ("fact", "op"):
        if key not in raw:
            raise RuleValidationError(f"Condition missing required key: {key}")
    if raw["op"] not in SUPPORTED_OPS:
        raise RuleValidationError(f"Unsupported op: {raw[chr(34)+chr(111)+chr(112)+chr(34)]}")
    return Condition(fact=str(raw["fact"]), op=str(raw["op"]), value=raw.get("value"))


def _parse_rule(raw: dict) -> Rule:
    for key in ("id", "version", "source", "when", "then"):
        if key not in raw:
            raise RuleValidationError(f"Rule missing required key: {key}")
    src = raw["source"]
    source = RuleSource(
        organization=str(src.get("organization", "PENDIENTE")),
        document=str(src.get("document", "PENDIENTE")),
        year=int(src.get("year", 0)),
        url=str(src.get("url", "")),
    )
    when = raw["when"]
    if not isinstance(when, dict):
        raise RuleValidationError(f"Rule {raw[chr(105)+chr(100)]}: when must be a dict")
    all_conds = tuple(_parse_condition(c) for c in when.get("all", []))
    any_conds = tuple(_parse_condition(c) for c in when.get("any", []))
    then = raw["then"]
    finding = None
    if "finding" in then:
        f = then["finding"]
        finding = Finding(
            code=str(f["code"]),
            severity=Severity(f.get("severity", "info")),
            message=str(f.get("message", "")),
        )
    then_obj = RuleThen(
        finding=finding,
        allow=tuple(then.get("allow", [])),
        escalate=then.get("escalate"),
    )
    return Rule(
        id=str(raw["id"]),
        version=str(raw["version"]),
        source=source,
        reviewed_by=str(raw.get("reviewed_by", "PENDIENTE")),
        all_conditions=all_conds,
        any_conditions=any_conds,
        then=then_obj,
    )


def load_rules_from_file(path: Path) -> list[Rule]:
    with path.open("r", encoding="utf-8") as fh:
        data: Any = yaml.safe_load(fh)
    if not isinstance(data, list):
        raise RuleValidationError(f"{path}: top-level YAML must be a list of rules")
    return [_parse_rule(item) for item in data]


def load_rules_from_dir(directory: Path) -> list[Rule]:
    rules: list[Rule] = []
    for path in sorted(directory.glob("*.yaml")):
        rules.extend(load_rules_from_file(path))
    if not rules:
        raise RuleValidationError(f"No rules found in {directory}")
    return rules


def ruleset_version(rules: list[Rule]) -> str:
    """Deterministic version string based on rule ids and versions."""
    parts = sorted(f"{r.id}@{r.version}" for r in rules)
    return "|".join(parts)
