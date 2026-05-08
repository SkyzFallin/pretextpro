<p align="center"><img src="banner.svg" alt="pretextpro" width="760"></p>

# pretextpro

> **Authorized Use Only.** This tool is for authorized red-team
> pre-engagement planning. Do not run it against targets you are not
> contracted in writing to assess.

Author: SkyzFallin

## What It Does

OSINT building profiler and pretext-recommendation scaffold.

Given an address, `pretextpro`:

1. Geocodes via OpenStreetMap Nominatim.
2. Pulls the OSM building polygon, levels, height, entrances, and POIs
   (likely tenants in the footprint, neighbouring context within a small
   radius) via the Overpass API.
3. Scores a data-driven catalog of nine pretexts (printer/copier repair,
   HVAC, ISP, telecom, pest control, fire/life safety, janitorial,
   courier, vending) against the profile and emits a ranked list.
4. Renders a Markdown plan skeleton with the building profile and pretext
   selection filled in.

The vendor-identification, cover-story, entry-strategy, talking-points,
escape-route, and photo-target sections are intentionally **not**
auto-generated. The plan template leaves them as `_TODO_` for the
operator to draft and the engagement lead to review. This scope was a
deliberate decision; see "Scope" below.

## Quick Start

```
pipx install .
pretextpro --list-pretexts
pretextpro "1600 Pennsylvania Ave NW, Washington DC" -o plan.md --json plan.json
```

No API keys required. Nominatim and Overpass are public; please respect
their usage policies and don't hammer them in loops.

## Usage Options

```
pretextpro <target> [flags]
  <target>                Address or "Company, City"
  --pretext <id>          Force pretext id (see --list-pretexts)
  --suggest-only          Print recommendations and exit
  --list-pretexts         Print catalog and exit
  -o, --output <path>     Markdown plan path (default: plan.md)
  --json <path>           Also write JSON
  --bundle <path>         Write evidence bundle ZIP
  -v, --verbose
  --no-color
  --version
```

## Scope

This build deliberately ships only the non-impersonation pieces:

| In scope | Out of scope |
| --- | --- |
| OSM building profile (footprint, levels, entrances, POIs) | Vendor identification (target site scraping, Street View OCR, permit search, social-media inference) |
| Data-driven pretext catalog and signal-based recommender | Cover-story narrative generation |
| Markdown / JSON / ZIP bundle output | Entry-strategy, talking-points, escape-route, photo-target sections |
| Authorization fields stamped on every plan | Cover documents (badges, work orders, business cards) — never |

The ranked catalog and building profile are useful pre-engagement inputs;
the operator drafts the impersonation-specific sections under their
engagement scope and applicable law.

## Pretext Catalog

Defined in [`pretextpro/data/pretext_signals.yaml`](pretextpro/data/pretext_signals.yaml).
Each entry has a base score and a list of signal/weight pairs evaluated
against the building profile. Adding or tuning a pretext is a YAML edit —
no code changes.

## Tests

```
pip install -e ".[dev]"
pytest -q
```

## Notes

- Nominatim and Overpass are rate-limited. For repeated queries against
  the same target, cache the JSON output; do not re-run from scratch.
- OSM data quality varies. Outside well-mapped metros, expect missing
  building polygons and entrance nodes — the plan flags this in the
  "Risk Flags" section.

## License

MIT — see [LICENSE](LICENSE).
