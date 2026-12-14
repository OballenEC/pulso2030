"""Domain models. Pure dataclasses, no I/O."""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Any, Optional


class Severity(str, Enum):
    INFO = "info"
    LOW = "low"
    MODERATE = "moderate"
    HIGH = "high"


class EngineStatus(str, Enum):
    OK = "ok"
    NO_RULES_FIRED = "no_rules_fired"
    BLOCKED = "blocked"


@dataclass(frozen=True)
class RuleSource:
    organization: str
    document: str
    year: int
    url: str = ""


@dataclass(frozen=True)
class Finding:
    code: str
    severity: Severity
    message: str = ""


@dataclass(frozen=True)
class Condition:
    fact: str
    op: str
    value: Any

    def describe(self) -> str:
        return f"{self.fact} {self.op} {self.value!r}"


@dataclass(frozen=True)
class RuleThen:
    finding: Finding | None
    allow: tuple[str, ...]
    escalate: str | None


@dataclass(frozen=True)
class Rule:
    id: str
    version: str
    source: RuleSource
    reviewed_by: str
    all_conditions: tuple[Condition, ...]
    any_conditions: tuple[Condition, ...]
    then: RuleThen

    def describe(self) -> str:
        return f"{self.id}@{self.version}"


@dataclass(frozen=True)
class RuleEvaluation:
    rule_id: str
    rule_version: str
    fired: bool
    matched_conditions: tuple[str, ...]
    failed_conditions: tuple[str, ...]
    outputs: tuple[str, ...]

    def to_dict(self) -> dict[str, Any]:
        return {
            "rule_id": self.rule_id,
            "rule_version": self.rule_version,
            "fired": self.fired,
            "matched_conditions": list(self.matched_conditions),
            "failed_conditions": list(self.failed_conditions),
            "outputs": list(self.outputs),
        }


@dataclass(frozen=True)
class AssessmentResult:
    ruleset_version: str
    findings: tuple[Finding, ...]
    allowed_intervention_ids: tuple[str, ...]
    trace: tuple[RuleEvaluation, ...]
    engine_status: EngineStatus
    profile_id: str = ""

    def to_dict(self) -> dict[str, Any]:
        return {
            "ruleset_version": self.ruleset_version,
            "findings": [
                {"code": f.code, "severity": f.severity.value, "message": f.message}
                for f in self.findings
            ],
            "allowed_intervention_ids": list(self.allowed_intervention_ids),
            "trace": [t.to_dict() for t in self.trace],
            "engine_status": self.engine_status.value,
        }


@dataclass(frozen=True)
class Intervention:
    id: str
    title: str
    type: str
    com_b_target: str
    duration_min: int
    description: str
    steps: tuple[str, ...]


@dataclass(frozen=True)
class BarrierProfile:
    code: str
    com_b: str
    description: str
    preferred_intervention_types: tuple[str, ...]
    min_duration_min: int = 0


@dataclass(frozen=True)
class Assignment:
    id: str
    profile_id: str
    intervention_id: str
    status: str
    barrier_code: str
    com_b_target: str
    reason: str
    adapted_text: Optional[dict] = None


@dataclass(frozen=True)
class Profile:
    profile_id: str
    age: int
    sex_at_birth: str | None = None
    family_history: tuple[str, ...] = ()
    physical_activity: str = "moderate"
    diet_pattern: str = "fair"
    tobacco: str = "never"
    sleep_quality: str = "fair"
    barriers: tuple[str, ...] = ()
    last_systolic: int | None = None
    last_diastolic: int | None = None
    pregnancy: bool = False

    def facts(self) -> dict[str, Any]:
        return {
            "age": self.age,
            "sex_at_birth": self.sex_at_birth,
            "family_history": list(self.family_history),
            "physical_activity": self.physical_activity,
            "diet_pattern": self.diet_pattern,
            "tobacco": self.tobacco,
            "sleep_quality": self.sleep_quality,
            "barriers": list(self.barriers),
            "last_systolic": self.last_systolic,
            "last_diastolic": self.last_diastolic,
            "pregnancy": self.pregnancy,
        }
