"""OSM-based building profile via Overpass API.

Pure OSINT: no contact with the target. Identifies the building polygon
containing a coordinate, then enumerates entrance nodes and POIs that
fall inside the footprint (likely tenants) and within a small radius
(neighbouring context).
"""
from __future__ import annotations

from typing import Any

import httpx
from shapely.geometry import Point, Polygon

from pretextpro.core.target import BuildingProfile

OVERPASS_URL = "https://overpass-api.de/api/interpreter"
USER_AGENT = "pretextpro/0.1"

POI_KEYS = ("amenity", "shop", "office", "healthcare", "industrial", "craft", "leisure", "tourism")


def _overpass(query: str, *, timeout: float = 60.0) -> dict[str, Any]:
    r = httpx.post(
        OVERPASS_URL,
        data={"data": query},
        headers={"User-Agent": USER_AGENT},
        timeout=timeout,
    )
    r.raise_for_status()
    return r.json()


def _building_query(lat: float, lon: float, radius_m: int = 30) -> str:
    return f"""
[out:json][timeout:45];
(
  way(around:{radius_m},{lat},{lon})["building"];
  relation(around:{radius_m},{lat},{lon})["building"];
);
out body geom tags;
"""


def _pois_query(lat: float, lon: float, radius_m: int = 120) -> str:
    filt = "".join(f'["{k}"]' for k in POI_KEYS)
    # OR over keys - emit one query per key to avoid the "AND" semantics
    parts = []
    for k in POI_KEYS:
        parts.append(f'node(around:{radius_m},{lat},{lon})["{k}"];')
        parts.append(f'way(around:{radius_m},{lat},{lon})["{k}"];')
    body = "\n  ".join(parts)
    return f"""
[out:json][timeout:45];
(
  {body}
);
out center tags;
"""


def _entrances_query(lat: float, lon: float, radius_m: int = 60) -> str:
    return f"""
[out:json][timeout:45];
(
  node(around:{radius_m},{lat},{lon})["entrance"];
  node(around:{radius_m},{lat},{lon})["door"];
);
out body tags;
"""


def _pick_containing_building(
    elements: list[dict[str, Any]], lat: float, lon: float
) -> dict[str, Any] | None:
    """Pick the building element whose polygon contains the geocoded point;
    fall back to the nearest one."""
    pt = Point(lon, lat)
    candidates: list[tuple[float, dict[str, Any], Polygon | None]] = []
    for el in elements:
        if el.get("type") not in ("way", "relation"):
            continue
        geom = el.get("geometry") or []
        coords = [(g["lon"], g["lat"]) for g in geom if "lon" in g and "lat" in g]
        if len(coords) < 3:
            candidates.append((float("inf"), el, None))
            continue
        try:
            poly = Polygon(coords)
        except Exception:
            continue
        if not poly.is_valid:
            poly = poly.buffer(0)
        d = poly.distance(pt)
        candidates.append((d, el, poly))
    if not candidates:
        return None
    candidates.sort(key=lambda x: x[0])
    dist, el, poly = candidates[0]
    el["_polygon"] = poly
    return el


def _polygon_for(el: dict[str, Any]) -> Polygon | None:
    if "_polygon" in el:
        return el["_polygon"]
    geom = el.get("geometry") or []
    coords = [(g["lon"], g["lat"]) for g in geom if "lon" in g and "lat" in g]
    if len(coords) < 3:
        return None
    try:
        poly = Polygon(coords)
        if not poly.is_valid:
            poly = poly.buffer(0)
        return poly
    except Exception:
        return None


def _approx_area_m2(poly: Polygon) -> float:
    """Rough metric area for a small WGS84 polygon. For larger work use pyproj."""
    if poly.is_empty:
        return 0.0
    cy = poly.centroid.y
    import math

    m_per_deg_lat = 111_320.0
    m_per_deg_lon = 111_320.0 * math.cos(math.radians(cy))
    # scale degrees → metres
    minx, miny, maxx, maxy = poly.bounds
    # use shoelace on scaled coords
    scaled = Polygon(
        [(x * m_per_deg_lon, y * m_per_deg_lat) for x, y in poly.exterior.coords]
    )
    return float(scaled.area)


def _poi_record(el: dict[str, Any]) -> dict[str, Any]:
    tags = el.get("tags", {}) or {}
    if el.get("type") == "node":
        lat, lon = el.get("lat"), el.get("lon")
    else:
        c = el.get("center") or {}
        lat, lon = c.get("lat"), c.get("lon")
    name = tags.get("name") or tags.get("operator") or tags.get("brand")
    cat = next((tags[k] for k in POI_KEYS if k in tags), None)
    return {
        "id": el.get("id"),
        "type": el.get("type"),
        "lat": lat,
        "lon": lon,
        "name": name,
        "category": cat,
        "tags": tags,
    }


def build_profile(
    address: str,
    lat: float,
    lon: float,
    *,
    poi_radius_m: int = 120,
    entrance_radius_m: int = 60,
    building_radius_m: int = 30,
) -> BuildingProfile:
    profile = BuildingProfile(address=address, lat=lat, lon=lon)

    # Building polygon
    try:
        b = _overpass(_building_query(lat, lon, building_radius_m))
        building = _pick_containing_building(b.get("elements", []), lat, lon)
    except httpx.HTTPError as e:
        profile.notes.append(f"overpass building query failed: {e}")
        building = None

    polygon: Polygon | None = None
    if building:
        tags = building.get("tags", {}) or {}
        profile.osm_id = building.get("id")
        profile.osm_type = building.get("type")
        profile.building_tag = tags.get("building")
        profile.raw_tags = {k: v for k, v in tags.items()}
        if "building:levels" in tags:
            try:
                profile.levels = int(float(tags["building:levels"]))
            except ValueError:
                pass
        if "height" in tags:
            try:
                profile.height_m = float(str(tags["height"]).split()[0])
            except ValueError:
                pass
        if profile.levels is None and profile.height_m:
            profile.levels = max(1, int(profile.height_m // 3.5))
            profile.notes.append("levels estimated from height tag (3.5m per floor)")
        polygon = _polygon_for(building)
        if polygon is not None:
            profile.footprint_m2 = round(_approx_area_m2(polygon), 1)
    else:
        profile.notes.append("no OSM building polygon found near the geocoded point")

    # Entrances
    try:
        ents = _overpass(_entrances_query(lat, lon, entrance_radius_m))
        for el in ents.get("elements", []):
            if el.get("type") != "node":
                continue
            tags = el.get("tags", {}) or {}
            entrance_kind = tags.get("entrance") or tags.get("door")
            elat, elon = el.get("lat"), el.get("lon")
            inside = False
            if polygon is not None and elat is not None and elon is not None:
                inside = polygon.contains(Point(elon, elat)) or polygon.distance(
                    Point(elon, elat)
                ) < 1e-5
            profile.entrances.append(
                {
                    "id": el.get("id"),
                    "lat": elat,
                    "lon": elon,
                    "kind": entrance_kind,
                    "in_footprint": inside,
                    "tags": tags,
                }
            )
    except httpx.HTTPError as e:
        profile.notes.append(f"overpass entrance query failed: {e}")

    # POIs
    try:
        pois = _overpass(_pois_query(lat, lon, poi_radius_m))
        for el in pois.get("elements", []):
            rec = _poi_record(el)
            if rec["lat"] is None or rec["lon"] is None:
                continue
            if polygon is not None and polygon.contains(Point(rec["lon"], rec["lat"])):
                profile.tenant_pois.append(rec)
            else:
                profile.nearby_pois.append(rec)
    except httpx.HTTPError as e:
        profile.notes.append(f"overpass POI query failed: {e}")

    return profile
