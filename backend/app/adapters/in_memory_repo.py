"""Implementacion en memoria del repositorio (para MVP y tests)."""
from app.domain.models import Profile, AssessmentResult
from app.domain.behavior.mapping import SelectionResult


class InMemoryRepository:
    def __init__(self) -> None:
        self._profiles: dict[str, Profile] = {}
        self._assessments: dict[str, AssessmentResult] = {}
        self._assignments: dict[str, SelectionResult] = {}

    def save_profile(self, profile: Profile) -> None:
        self._profiles[profile.profile_id] = profile

    def get_profile(self, profile_id: str) -> Profile | None:
        return self._profiles.get(profile_id)

    def save_assessment(self, assessment_id: str, result: AssessmentResult) -> None:
        self._assessments[assessment_id] = result

    def get_assessment(self, assessment_id: str) -> AssessmentResult | None:
        return self._assessments.get(assessment_id)

    def save_assignment(self, assignment_id: str, selection: SelectionResult) -> None:
        self._assignments[assignment_id] = selection

    def get_assignment(self, assignment_id: str) -> SelectionResult | None:
        return self._assignments.get(assignment_id)
