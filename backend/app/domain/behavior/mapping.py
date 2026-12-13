"""Map a user barriers to a single intervention from the allowed set."""
from __future__ import annotations

from dataclasses import dataclass

from app.domain.models import BarrierProfile, Intervention


@dataclass(frozen=True)
class SelectionResult:
    intervention_id: str
    barrier_code: str
    com_b_target: str
    score: float
    reason: str


def _score_intervention(intervention: Intervention, barrier: BarrierProfile) -> float:
    score = 0.0
    if intervention.com_b_target == barrier.com_b:
        score += 5.0
    if intervention.type in barrier.preferred_intervention_types:
        score += 3.0
    if intervention.duration_min >= barrier.min_duration_min:
        score += 1.0
    else:
        score -= 2.0
    return score


def select_intervention(
    barrier_codes: tuple[str, ...],
    allowed_intervention_ids: tuple[str, ...],
    catalog: dict[str, Intervention],
    barriers: dict[str, BarrierProfile],
) -> SelectionResult | None:
    allowed = [catalog[i] for i in allowed_intervention_ids if i in catalog]

    for code in barrier_codes:
        barrier = barriers.get(code)
        if barrier is None:
            continue
        best: tuple[float, Intervention] | None = None
        for intervention in allowed:
            score = _score_intervention(intervention, barrier)
            if score > 0 and (best is None or score > best[0]):
                best = (score, intervention)
        if best is not None:
            return SelectionResult(
                intervention_id=best[1].id,
                barrier_code=code,
                com_b_target=barrier.com_b,
                score=best[0],
                reason=f"Barrier {code} matched intervention type {best[1].type} targeting {barrier.com_b}",
            )

    if allowed:
        return SelectionResult(
            intervention_id=allowed[0].id,
            barrier_code="fallback",
            com_b_target=allowed[0].com_b_target,
            score=0.0,
            reason="No barrier matched; returning first allowed intervention",
        )
    return None
