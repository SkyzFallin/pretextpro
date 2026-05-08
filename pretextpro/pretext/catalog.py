from __future__ import annotations

from dataclasses import dataclass
from importlib.resources import files
from typing import Any

import yaml


@dataclass(frozen=True)
class Pretext:
    id: str
    name: str
    summary: str
    base_score: int
    signals: list[dict[str, Any]]


def load_catalog(path: str | None = None) -> list[Pretext]:
    if path is None:
        text = files("pretextpro.data").joinpath("pretext_signals.yaml").read_text(encoding="utf-8")
    else:
        with open(path, "r", encoding="utf-8") as f:
            text = f.read()
    raw = yaml.safe_load(text) or {}
    out: list[Pretext] = []
    for entry in raw.get("pretexts", []):
        out.append(
            Pretext(
                id=entry["id"],
                name=entry["name"],
                summary=entry.get("summary", "").strip(),
                base_score=int(entry.get("base_score", 0)),
                signals=list(entry.get("signals", [])),
            )
        )
    return out
