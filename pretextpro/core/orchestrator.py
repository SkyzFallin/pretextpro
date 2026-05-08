from __future__ import annotations

from dataclasses import dataclass

from pretextpro.core.geocode import geocode
from pretextpro.core.target import BuildingProfile
from pretextpro.pretext.catalog import Pretext, load_catalog
from pretextpro.pretext.recommender import Recommendation, recommend
from pretextpro.profile.osm import build_profile


@dataclass
class PlanResult:
    profile: BuildingProfile
    recommendations: list[Recommendation]
    selected: Recommendation


def select_recommendation(
    recs: list[Recommendation], force_id: str | None
) -> Recommendation:
    if force_id is None:
        return recs[0]
    for r in recs:
        if r.pretext.id == force_id:
            return r
    raise ValueError(f"Pretext {force_id!r} not in catalog")


def run(
    target: str,
    *,
    force_pretext: str | None = None,
    catalog_path: str | None = None,
) -> PlanResult:
    geo = geocode(target)
    lat = float(geo["lat"])
    lon = float(geo["lon"])
    profile = build_profile(target, lat, lon)
    catalog: list[Pretext] = load_catalog(catalog_path)
    recs = recommend(profile, catalog)
    selected = select_recommendation(recs, force_pretext)
    return PlanResult(profile=profile, recommendations=recs, selected=selected)
