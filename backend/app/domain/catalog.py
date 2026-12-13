"""Load and validate the intervention catalog."""
from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

from app.domain.models import Intervention


class CatalogError(ValueError):
    """Raised when the intervention catalog is malformed."""


def load_catalog(path: Path) -> dict[str, Intervention]:
    with path.open("r", encoding="utf-8") as fh:
        data: Any = yaml.safe_load(fh)
    if not isinstance(data, dict) or "interventions" not in data:
        raise CatalogError("Catalog must have top-level interventions list")
    result: dict[str, Intervention] = {}
    for raw in data["interventions"]:
        iid = raw.get("id")
        if not iid:
            raise CatalogError("Intervention missing id")
        if iid in result:
            raise CatalogError(f"Duplicate intervention id: {iid}")
        result[iid] = Intervention(
            id=iid,
            title=str(raw.get("title", "")),
            type=str(raw.get("type", "")),
            com_b_target=str(raw.get("com_b_target", "")),
            duration_min=int(raw.get("duration_min", 0)),
            description=str(raw.get("description", "")),
            steps=tuple(raw.get("steps", [])),
        )
    return result
