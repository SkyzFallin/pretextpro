from dataclasses import dataclass, field
from typing import Any


@dataclass
class BuildingProfile:
    address: str
    lat: float | None = None
    lon: float | None = None
    osm_id: int | None = None
    osm_type: str | None = None
    building_tag: str | None = None
    levels: int | None = None
    height_m: float | None = None
    footprint_m2: float | None = None
    entrances: list[dict[str, Any]] = field(default_factory=list)
    tenant_pois: list[dict[str, Any]] = field(default_factory=list)
    nearby_pois: list[dict[str, Any]] = field(default_factory=list)
    raw_tags: dict[str, str] = field(default_factory=dict)
    notes: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "address": self.address,
            "lat": self.lat,
            "lon": self.lon,
            "osm_id": self.osm_id,
            "osm_type": self.osm_type,
            "building_tag": self.building_tag,
            "levels": self.levels,
            "height_m": self.height_m,
            "footprint_m2": self.footprint_m2,
            "entrances": self.entrances,
            "tenant_pois": self.tenant_pois,
            "nearby_pois": self.nearby_pois,
            "raw_tags": self.raw_tags,
            "notes": self.notes,
        }
