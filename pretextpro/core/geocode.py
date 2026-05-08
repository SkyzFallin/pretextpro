from __future__ import annotations

import httpx

NOMINATIM_URL = "https://nominatim.openstreetmap.org/search"
USER_AGENT = "pretextpro/0.1 (+https://github.com/SkyzFallin/pretextpro)"


class GeocodeError(RuntimeError):
    pass


def geocode(query: str, *, timeout: float = 20.0) -> dict:
    """Resolve an address or place name to lat/lng via Nominatim.

    Returns the raw top result dict; raises GeocodeError if no match.
    """
    params = {"q": query, "format": "jsonv2", "limit": 1, "addressdetails": 1}
    headers = {"User-Agent": USER_AGENT, "Accept": "application/json"}
    r = httpx.get(NOMINATIM_URL, params=params, headers=headers, timeout=timeout)
    r.raise_for_status()
    data = r.json()
    if not data:
        raise GeocodeError(f"No geocoding result for {query!r}")
    return data[0]
