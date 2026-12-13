"""Deterministic rule evaluation engine. Same input -> same output. Always."""
from __future__ import annotations

from typing import Any

from app.domain.models import (
    AssessmentResult,
    Condition,
    EngineStatus,
    Finding,
    Rule,
    RuleEvaluation,
)
from app.domain.rules.loader import ruleset_version


def _evaluate_condition(condition: Condition, facts: dict[str, Any]) -> bool:
    fact_value = facts.get(condition.fact)
    op = condition.op
    expected = condition.value

    if op == "exists":
        return fact_value is not None
    if fact_value is None:
        return False
    if op == "eq":
        return fact_value == expected
    if op == "ne":
        return fact_value != expected
    if op == "gt":
        return fact_value > expected
    if op == "gte":
        return fact_value >= expected
    if op == "lt":
        return fact_value < expected
    if op == "lte":
        return fact_value <= expected
    if op == "in":
        return fact_value in expected
    if op == "contains":
        try:
            return expected in fact_value
        except TypeError:
            return False
    raise ValueError(f"Unsupported operator: {op}")


def _evaluate_rule(rule: Rule, facts: dict[str, Any]) -> RuleEvaluation:
    matched: list[str] = []
    failed: list[str] = []

    for cond in rule.all_conditions:
        ok = _evaluate_condition(cond, facts)
        (matched if ok else failed).append(cond.describe())

    any_ok = True
    if rule.any_conditions:
        any_results = [(c.describe(), _evaluate_condition(c, facts)) for c in rule.any_conditions]
        any_ok = any(r for _, r in any_results)
        for desc, ok in any_results:
            (matched if ok else failed).append(desc)

    fired = not failed and any_ok
    outputs = tuple(rule.then.allow) if fired else ()
    return RuleEvaluation(
        rule_id=rule.id,
        rule_version=rule.version,
        fired=fired,
        matched_conditions=tuple(matched),
        failed_conditions=tuple(failed),
        outputs=outputs,
    )


def evaluate(rules: list[Rule], facts: dict[str, Any]) -> AssessmentResult:
    trace = [_evaluate_rule(rule, facts) for rule in rules]
    fired_rules = [r for r, t in zip(rules, trace) if t.fired]
    findings: list[Finding] = []
    allowed: list[str] = []
    seen: set[str] = set()
    for rule in fired_rules:
        if rule.then.finding is not None:
            findings.append(rule.then.finding)
        for intervention_id in rule.then.allow:
            if intervention_id not in seen:
                seen.add(intervention_id)
                allowed.append(intervention_id)
    status = EngineStatus.NO_RULES_FIRED if not fired_rules else EngineStatus.OK
    return AssessmentResult(
        ruleset_version=ruleset_version(rules),
        findings=tuple(findings),
        allowed_intervention_ids=tuple(allowed),
        trace=tuple(trace),
        engine_status=status,
    )
