"""Tests para el repositorio en memoria."""
from app.domain.models import Profile, AssessmentResult, EngineStatus, Assignment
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
    a = Assignment(
        id="as1", profile_id="p1", intervention_id="X", status="pending",
        barrier_code="b", com_b_target="c", reason="r"
    )
    repo.save_assignment(a)
    assert repo.get_assignment("as1") == a
    assert repo.get_assignment("as2") is None
    assert len(repo.get_assignments_for_profile("p1")) == 1

    # Test de actualizacion de estado
    updated = repo.update_assignment_status("as1", "completed")
    assert updated is not None
    assert updated.status == "completed"
    assert repo.get_assignment("as1").status == "completed"
