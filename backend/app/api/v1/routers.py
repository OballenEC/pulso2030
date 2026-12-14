"""Routers de la API v1."""
from pathlib import Path
import uuid
import os
import dataclasses
from fastapi import APIRouter, HTTPException, Request

from app.api.v1.schemas import (
    ProfileCreate, ProfileResponse, AssessmentRequest, AssessmentResponse,
    AssignmentRequest, AssignmentResponse, AssignmentStatusUpdate, DashboardResponse,
    FindingResponse, TraceResponse, AdaptedTextResponse
)
from app.domain.models import Profile, Assignment
from app.domain.rules import load_rules_from_dir, evaluate, ruleset_version
from app.domain.catalog import load_catalog
from app.domain.behavior import load_barriers, select_intervention

# IA y Guardarrailes
from app.adapters.template_ai import TemplateAI
from app.adapters.bedrock_ai import BedrockAI
from app.guardrails.output_validator import validate_ai_output, GuardrailException

router = APIRouter()
DATA_DIR = Path(__file__).resolve().parents[3] / "data"
RULES_DIR = DATA_DIR / "rules" / "v1"
CATALOG_PATH = DATA_DIR / "catalog" / "interventions.yaml"
BARRIERS_PATH = DATA_DIR / "catalog" / "barriers.yaml"

def get_ai_adapter():
    if os.getenv("AI_PROVIDER") == "bedrock":
        try:
            return BedrockAI()
        except Exception:
            return TemplateAI()
    return TemplateAI()

@router.post("/profiles", response_model=ProfileResponse)
def create_profile(profile_in: ProfileCreate, request: Request):
    pid = str(uuid.uuid4())
    profile = Profile(
        profile_id=pid, age=profile_in.age, sex_at_birth=profile_in.sex_at_birth,
        family_history=tuple(profile_in.family_history), physical_activity=profile_in.physical_activity,
        diet_pattern=profile_in.diet_pattern, tobacco=profile_in.tobacco, sleep_quality=profile_in.sleep_quality,
        barriers=tuple(profile_in.barriers), last_systolic=profile_in.last_systolic,
        last_diastolic=profile_in.last_diastolic, pregnancy=profile_in.pregnancy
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
    result = dataclasses.replace(result, profile_id=req.profile_id)
    aid = str(uuid.uuid4())
    request.app.state.repo.save_assessment(aid, result)
    return AssessmentResponse(
        assessment_id=aid, ruleset_version=result.ruleset_version,
        findings=[FindingResponse(code=f.code, severity=f.severity.value, message=f.message) for f in result.findings],
        allowed_intervention_ids=list(result.allowed_intervention_ids),
        trace=[TraceResponse(**t.to_dict()) for t in result.trace], engine_status=result.engine_status.value
    )

@router.post("/assignments", response_model=AssignmentResponse)
def propose_assignment(req: AssignmentRequest, request: Request):
    assessment = request.app.state.repo.get_assessment(req.assessment_id)
    if not assessment or assessment.profile_id != req.profile_id:
        raise HTTPException(status_code=403, detail="Evaluation does not belong to this profile")
        
    catalog = load_catalog(CATALOG_PATH)
    barriers_map = load_barriers(BARRIERS_PATH)
    sel = select_intervention(tuple(req.barriers), assessment.allowed_intervention_ids, catalog, barriers_map)
    if not sel:
        raise HTTPException(status_code=422, detail="No hay intervenciones disponibles")
        
    intervention = catalog[sel.intervention_id]
    ai_context = {"barriers": req.barriers}
    
    # Intentar IA con fallback automatico
    adapter = get_ai_adapter()
    try:
        ai_output = adapter.adapt(intervention, ai_context)
        validated_output = validate_ai_output(ai_output, intervention)
    except Exception as e:
        print(f"ALERTA FALLBACK IA: {e}. Usando TemplateAI.")
        ai_output = TemplateAI().adapt(intervention, ai_context)
        validated_output = validate_ai_output(ai_output, intervention)
    
    as_id = str(uuid.uuid4())
    assignment = Assignment(
        id=as_id, profile_id=req.profile_id, intervention_id=sel.intervention_id,
        status="pending", barrier_code=sel.barrier_code, com_b_target=sel.com_b_target,
        reason=sel.reason, adapted_text=validated_output
    )
    request.app.state.repo.save_assignment(assignment)
    
    return AssignmentResponse(
        assignment_id=as_id, intervention_id=sel.intervention_id, status="pending",
        barrier_code=sel.barrier_code, com_b_target=sel.com_b_target, reason=sel.reason,
        adapted_text=AdaptedTextResponse(**validated_output)
    )

@router.patch("/assignments/{assignment_id}", response_model=AssignmentResponse)
def update_assignment(assignment_id: str, update: AssignmentStatusUpdate, request: Request):
    updated = request.app.state.repo.update_assignment_status(assignment_id, update.status)
    if not updated:
        raise HTTPException(status_code=404, detail="Asignacion no encontrada")
    
    adapted = AdaptedTextResponse(**updated.adapted_text) if updated.adapted_text else None
    return AssignmentResponse(
        assignment_id=updated.id, intervention_id=updated.intervention_id, status=updated.status,
        barrier_code=updated.barrier_code, com_b_target=updated.com_b_target, reason=updated.reason,
        adapted_text=adapted
    )

@router.get("/dashboard/{profile_id}", response_model=DashboardResponse)
def get_dashboard(profile_id: str, request: Request):
    assignments = request.app.state.repo.get_assignments_for_profile(profile_id)
    if not assignments and not request.app.state.repo.get_profile(profile_id):
        raise HTTPException(status_code=404, detail="Perfil no encontrado")
    
    pending = [a for a in assignments if a.status == "pending"]
    completed = [a for a in assignments if a.status == "completed"]
    total = len(assignments)
    rate = (len(completed) / total) if total > 0 else 0.0
    
    def to_resp(a):
        adapted = AdaptedTextResponse(**a.adapted_text) if a.adapted_text else None
        return AssignmentResponse(
            assignment_id=a.id, intervention_id=a.intervention_id, status=a.status,
            barrier_code=a.barrier_code, com_b_target=a.com_b_target, reason=a.reason,
            adapted_text=adapted
        )
        
    return DashboardResponse(
        profile_id=profile_id,
        pending_actions=[to_resp(a) for a in pending],
        completed_actions=[to_resp(a) for a in completed],
        gap_closure_rate=rate
    )

@router.get("/meta/ruleset")
def get_ruleset_meta():
    rules = load_rules_from_dir(RULES_DIR)
    return {"version": ruleset_version(rules), "total_rules": len(rules), "status": "pendiente_validacion_clinica"}
