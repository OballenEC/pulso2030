"""Routers de la API v1. Solo orquestan dominio y repositorios."""
from pathlib import Path
import uuid
from fastapi import APIRouter, HTTPException, Request

from app.api.v1.schemas import (
    ProfileCreate, ProfileResponse, AssessmentRequest, AssessmentResponse,
    AssignmentRequest, AssignmentResponse, FindingResponse, TraceResponse
)
from app.domain.models import Profile
from app.domain.rules import load_rules_from_dir, evaluate
from app.domain.catalog import load_catalog
from app.domain.behavior import load_barriers, select_intervention

router = APIRouter()
DATA_DIR = Path(__file__).resolve().parents[3] / "data"
RULES_DIR = DATA_DIR / "rules" / "v1"
CATALOG_PATH = DATA_DIR / "catalog" / "interventions.yaml"
BARRIERS_PATH = DATA_DIR / "catalog" / "barriers.yaml"

@router.post("/profiles", response_model=ProfileResponse)
def create_profile(profile_in: ProfileCreate, request: Request):
    pid = str(uuid.uuid4())
    profile = Profile(
        profile_id=pid,
        age=profile_in.age,
        sex_at_birth=profile_in.sex_at_birth,
        family_history=tuple(profile_in.family_history),
        physical_activity=profile_in.physical_activity,
        diet_pattern=profile_in.diet_pattern,
        tobacco=profile_in.tobacco,
        sleep_quality=profile_in.sleep_quality,
        barriers=tuple(profile_in.barriers),
        last_systolic=profile_in.last_systolic,
        last_diastolic=profile_in.last_diastolic,
        pregnancy=profile_in.pregnancy
    )
    request.app.state.repo.save_profile(profile)
    return ProfileResponse(profile_id=pid, **profile_in.model_dump())

@router.post("/assessments", response_model=AssessmentResponse)
def run_assessment(req: AssessmentRequest, request: Request):
    profile = request.app.state.repo.get_profile(req.profile_id)
    if not profile:
        raise HTTPException(status_code=404, detail="Perfil no encontrado")
    
    rules = load_rules_from_dir(RULES_DIR)
    result = evaluate(rules, profile.facts())
    
    aid = str(uuid.uuid4())
    request.app.state.repo.save_assessment(aid, result)
    
    return AssessmentResponse(
        assessment_id=aid,
        ruleset_version=result.ruleset_version,
        findings=[FindingResponse(code=f.code, severity=f.severity.value, message=f.message) for f in result.findings],
        allowed_intervention_ids=list(result.allowed_intervention_ids),
        trace=[TraceResponse(**t.to_dict()) for t in result.trace],
        engine_status=result.engine_status.value
    )

@router.post("/assignments", response_model=AssignmentResponse)
def propose_assignment(req: AssignmentRequest, request: Request):
    assessment = request.app.state.repo.get_assessment(req.assessment_id)
    if not assessment:
        raise HTTPException(status_code=404, detail="Evaluacion no encontrada")
    
    catalog = load_catalog(CATALOG_PATH)
    barriers = load_barriers(BARRIERS_PATH)
    sel = select_intervention(tuple(req.barriers), assessment.allowed_intervention_ids, catalog, barriers)
    
    if not sel:
        raise HTTPException(status_code=422, detail="No hay intervenciones disponibles para este perfil")
    
    as_id = str(uuid.uuid4())
    request.app.state.repo.save_assignment(as_id, sel)
    
    return AssignmentResponse(
        assignment_id=as_id, intervention_id=sel.intervention_id,
        barrier_code=sel.barrier_code, com_b_target=sel.com_b_target, reason=sel.reason
    )

@router.get("/meta/ruleset")
def get_ruleset_meta():
    rules = load_rules_from_dir(RULES_DIR)
    return {
        "version": ruleset_version(rules),
        "total_rules": len(rules),
        "status": "pendiente_validacion_clinica"
    }
