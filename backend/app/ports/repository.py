"""Contratos de persistencia (Protocols)."""
from typing import Protocol

from app.domain.models import Profile, AssessmentResult
from app.domain.behavior.mapping import SelectionResult


class ProfileRepository(Protocol):
    def save_profile(self, profile: Profile) -> None: ...
    def get_profile(self, profile_id: str) -> Profile | None: ...


class AssessmentRepository(Protocol):
    def save_assessment(self, assessment_id: str, result: AssessmentResult) -> None: ...
    def get_assessment(self, assessment_id: str) -> AssessmentResult | None: ...


class AssignmentRepository(Protocol):
    def save_assignment(self, assignment_id: str, selection: SelectionResult) -> None: ...
    def get_assignment(self, assignment_id: str) -> SelectionResult | None: ...
