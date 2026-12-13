"""Implementacion en memoria del repositorio (para MVP y tests)."""
from app.domain.models import Profile, AssessmentResult, Assignment


class InMemoryRepository:
    def __init__(self) -> None:
        self._profiles: dict[str, Profile] = {}
        self._assessments: dict[str, AssessmentResult] = {}
        self._assignments: dict[str, Assignment] = {}

    def save_profile(self, profile: Profile) -> None:
        self._profiles[profile.profile_id] = profile

    def get_profile(self, profile_id: str) -> Profile | None:
        return self._profiles.get(profile_id)

    def save_assessment(self, assessment_id: str, result: AssessmentResult) -> None:
        self._assessments[assessment_id] = result

    def get_assessment(self, assessment_id: str) -> AssessmentResult | None:
        return self._assessments.get(assessment_id)

    def save_assignment(self, assignment: Assignment) -> None:
        self._assignments[assignment.id] = assignment

    def get_assignment(self, assignment_id: str) -> Assignment | None:
        return self._assignments.get(assignment_id)

    def get_assignments_for_profile(self, profile_id: str) -> list[Assignment]:
        return [a for a in self._assignments.values() if a.profile_id == profile_id]

    def update_assignment_status(self, assignment_id: str, status: str) -> Assignment | None:
        import dataclasses
        current = self.get_assignment(assignment_id)
        if not current:
            return None
        updated = dataclasses.replace(current, status=status)
        self._assignments[assignment_id] = updated
        return updated
