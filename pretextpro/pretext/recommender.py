from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from pretextpro.core.target import BuildingProfile
from pretextpro.pretext.catalog import Pretext


@dataclass
class Recommendation:
    pretext: Pretext
    score: int
    reasons: list[str]


def _profile_features(p: BuildingProfile) -> dict[str, Any]:
    tenant_categories = [t.get("category") for t in p.tenant_pois if t.get("category")]
    nearby_categories = [t.get("category") for t in p.nearby_pois if t.get("category")]
    tenant_count = len({(t.get("name"), t.get("id")) for t in p.tenant_pois})
    return {
        "building_tag": p.building_tag,
        "levels": p.levels,
        "tenant_count": tenant_count,
        "tenant_categories": tenant_categories,
        "nearby_categories": nearby_categories,
        "tenant_pois": p.tenant_pois,
    }


def _eval_match(rule: dict[str, Any], feat: dict[str, Any]) -> bool:
    if "building_tag_in" in rule:
        if feat["building_tag"] not in rule["building_tag_in"]:
            return False
    if "any_tenant_category_in" in rule:
        if not any(c in rule["any_tenant_category_in"] for c in feat["tenant_categories"]):
            return False
    if "any_nearby_category_in" in rule:
        if not any(c in rule["any_nearby_category_in"] for c in feat["nearby_categories"]):
            return False
    if "any_tenant_tag_kv" in rule:
        kv = rule["any_tenant_tag_kv"]
        ok = False
        for t in feat["tenant_pois"]:
            tags = t.get("tags") or {}
            if all(tags.get(k) == v for k, v in kv.items()):
                ok = True
                break
        if not ok:
            return False
    if "levels_gte" in rule:
        if feat["levels"] is None or feat["levels"] < rule["levels_gte"]:
            return False
    if "levels_lt" in rule:
        if feat["levels"] is None or feat["levels"] >= rule["levels_lt"]:
            return False
    if "tenant_count_gte" in rule:
        if feat["tenant_count"] < rule["tenant_count_gte"]:
            return False
    if "tenant_count_lt" in rule:
        if feat["tenant_count"] >= rule["tenant_count_lt"]:
            return False
    return True


def _describe(rule: dict[str, Any]) -> str:
    parts = []
    for k, v in rule.items():
        parts.append(f"{k}={v}")
    return ", ".join(parts)


def recommend(profile: BuildingProfile, catalog: list[Pretext]) -> list[Recommendation]:
    feat = _profile_features(profile)
    out: list[Recommendation] = []
    for px in catalog:
        score = px.base_score
        reasons: list[str] = [f"base score {px.base_score}"]
        for sig in px.signals:
            rule = sig.get("match", {})
            weight = int(sig.get("weight", 0))
            if _eval_match(rule, feat):
                score += weight
                sign = "+" if weight >= 0 else ""
                reasons.append(f"{sign}{weight} for [{_describe(rule)}]")
        out.append(Recommendation(pretext=px, score=score, reasons=reasons))
    out.sort(key=lambda r: r.score, reverse=True)
    return out
