from pretextpro.core.target import BuildingProfile
from pretextpro.output.markdown_writer import render_plan
from pretextpro.pretext.catalog import load_catalog
from pretextpro.pretext.recommender import recommend


def _profile():
    return BuildingProfile(
        address="123 Example St",
        lat=47.6, lon=-122.3,
        osm_id=1, osm_type="way",
        building_tag="office", levels=4, footprint_m2=1500.0,
        entrances=[{"id": 9, "lat": 47.6, "lon": -122.3, "kind": "main", "in_footprint": True, "tags": {}}],
        tenant_pois=[{"id": 2, "type": "node", "lat": 47.6, "lon": -122.3, "name": "Acme", "category": "office", "tags": {}}],
    )


def test_render_plan_includes_key_sections():
    p = _profile()
    recs = recommend(p, load_catalog())
    md = render_plan(p, recs, recs[0])
    assert "# Site Visit Plan" in md
    assert "## Pretext Selection" in md
    assert "## Vendor Identification" in md
    assert "_TODO_" in md  # operator-fill sections
    assert "Authorized Use Only" in md
    assert "123 Example St" in md


def test_template_handles_missing_data():
    p = BuildingProfile(address="bare")
    recs = recommend(p, load_catalog())
    md = render_plan(p, recs, recs[0])
    assert "unknown" in md
    assert "## Risk Flags" in md
