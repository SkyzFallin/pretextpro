from __future__ import annotations

import json
from typing import Any

from pretextpro.core.target import BuildingProfile
from pretextpro.pretext.recommender import Recommendation


def to_dict(
    profile: BuildingProfile,
    recommendations: list[Recommendation],
    selected: Recommendation,
) -> dict[str, Any]:
    return {
        "profile": profile.to_dict(),
        "recommendations": [
            {
                "id": r.pretext.id,
                "name": r.pretext.name,
                "score": r.score,
                "reasons": r.reasons,
            }
            for r in recommendations
        ],
        "selected": {
            "id": selected.pretext.id,
            "name": selected.pretext.name,
            "score": selected.score,
        },
    }


def write_json(path: str, data: dict[str, Any]) -> None:
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False, default=str)
