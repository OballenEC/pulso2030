"""Domain models. Pure dataclasses, no I/O."""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Any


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
