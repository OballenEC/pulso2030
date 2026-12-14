"""Contratos Pydantic para la API v1."""
from pydantic import BaseModel
from typing import Optional, Literal

class ProfileCreate(BaseModel):
    age: int
    sex_at_birth: Optional[str] = None
    family_history: list[str] = []
    physical_activity: str = "moderate"
    diet_pattern: str = "fair"
    tobacco: str = "never"
    sleep_quality: str = "fair"
    barriers: list[str] = []
    last_systolic: Optional[int] = None
    last_diastolic: Optional[int] = None
    pregnancy: bool = False

class ProfileResponse(ProfileCreate):
    profile_id: str

class AssessmentRequest(BaseModel):
    profile_id: str

class FindingResponse(BaseModel):
    code: str
    severity: str
    message: str

class TraceResponse(BaseModel):
    rule_id: str
    rule_version: str
    fired: bool
    matched_conditions: list[str]
    failed_conditions: list[str]
    outputs: list[str]

class AssessmentResponse(BaseModel):
    assessment_id: str
    ruleset_version: str
    findings: list[FindingResponse]
    allowed_intervention_ids: list[str]
    trace: list[TraceResponse]
    engine_status: str

class AssignmentRequest(BaseModel):
    profile_id: str
    assessment_id: str
    barriers: list[str]

class AdaptedTextResponse(BaseModel):
    headline: str
    why_this_matters: str
    action_steps: list[str]
    implementation_intention: dict

class AssignmentResponse(BaseModel):
    assignment_id: str
    intervention_id: str
    status: str
    barrier_code: str
    com_b_target: str
    reason: str
    adapted_text: Optional[AdaptedTextResponse] = None

class AssignmentStatusUpdate(BaseModel):
    status: Literal["completed"]

class DashboardResponse(BaseModel):
    profile_id: str
    pending_actions: list[AssignmentResponse]
    completed_actions: list[AssignmentResponse]
    gap_closure_rate: float
