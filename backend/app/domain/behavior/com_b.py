"""COM-B behaviour change model mapping."""
from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

from app.domain.models import BarrierProfile


VALID_COM_B = {
    "capability_physical",
    "capability_psychological",
    "opportunity_physical",
    "opportunity_social",
    "motivation_reflective",
    "motivation_automatic",
}


class BarrierMappingError(ValueError):
    """Raised when the barrier mapping file is malformed."""


def _parse_barrier(code: str, raw: dict) -> BarrierProfile:
    if "com_b" not in raw:
        raise BarrierMappingError(f"Barrier {code} missing com_b")
    if raw["com_b"] not in VALID_COM_B:
        raise BarrierMappingError(f"Barrier {code}: invalid com_b")
    return BarrierProfile(
        code=code,
        com_b=str(raw["com_b"]),
        description=str(raw.get("description", "")),
        preferred_intervention_types=tuple(raw.get("preferred_intervention_types", [])),
        min_duration_min=int(raw.get("min_duration_min", 0)),
    )


def load_barriers(path: Path) -> dict[str, BarrierProfile]:
    with path.open("r", encoding="utf-8") as fh:
        data: Any = yaml.safe_load(fh)
    if not isinstance(data, dict) or "barriers" not in data:
        raise BarrierMappingError("Mapping file must have top-level barriers key")
    result: dict[str, BarrierProfile] = {}
    for code, raw in data["barriers"].items():
        result[code] = _parse_barrier(code, raw)
    return result
