"""Tests para el repositorio en memoria."""
from app.domain.models import Profile, AssessmentResult, EngineStatus
from app.domain.behavior.mapping import SelectionResult
from app.adapters.in_memory_repo import InMemoryRepository


def test_profile_repo():
    repo = InMemoryRepository()
    p = Profile(profile_id="p1", age=30)
    repo.save_profile(p)
    assert repo.get_profile("p1") == p
    assert repo.get_profile("p2") is None


def test_assessment_repo():
    repo = InMemoryRepository()
    res = AssessmentResult(
        ruleset_version="v1", findings=(), allowed_intervention_ids=(),
        trace=(), engine_status=EngineStatus.OK
    )
    repo.save_assessment("a1", res)
    assert repo.get_assessment("a1") == res
    assert repo.get_assessment("a2") is None


def test_assignment_repo():
    repo = InMemoryRepository()
    sel = SelectionResult(
        intervention_id="X", barrier_code="b", com_b_target="c", score=1.0, reason="r"
    )
    repo.save_assignment("as1", sel)
    assert repo.get_assignment("as1") == sel
    assert repo.get_assignment("as2") is None
