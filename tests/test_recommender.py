from pretextpro.core.target import BuildingProfile
from pretextpro.pretext.catalog import load_catalog
from pretextpro.pretext.recommender import recommend


def test_default_office_picks_printer_repair():
    p = BuildingProfile(
        address="x",
        building_tag="office",
        levels=2,
        tenant_pois=[
            {"id": 1, "type": "node", "lat": 0, "lon": 0, "name": "A", "category": "office", "tags": {}},
            {"id": 2, "type": "node", "lat": 0, "lon": 0, "name": "B", "category": "office", "tags": {}},
        ],
    )
    recs = recommend(p, load_catalog())
    assert recs[0].pretext.id == "printer-repair"


def test_warehouse_prefers_hvac_or_fls_over_printer():
    p = BuildingProfile(address="x", building_tag="warehouse", levels=1)
    recs = recommend(p, load_catalog())
    top = recs[0].pretext.id
    assert top in {"hvac", "fls"}, f"unexpected top pretext: {top}"
    # printer-repair should be penalised below the top
    printer = next(r for r in recs if r.pretext.id == "printer-repair")
    assert printer.score < recs[0].score


def test_highrise_boosts_hvac_and_fls():
    low = BuildingProfile(address="x", building_tag="commercial", levels=2)
    high = BuildingProfile(address="x", building_tag="commercial", levels=10)
    catalog = load_catalog()
    low_hvac = next(r for r in recommend(low, catalog) if r.pretext.id == "hvac").score
    high_hvac = next(r for r in recommend(high, catalog) if r.pretext.id == "hvac").score
    assert high_hvac > low_hvac


def test_restaurant_tenant_boosts_pest_control():
    plain = BuildingProfile(address="x", building_tag="commercial")
    with_food = BuildingProfile(
        address="x",
        building_tag="commercial",
        tenant_pois=[
            {"id": 1, "type": "node", "lat": 0, "lon": 0, "name": "Cafe", "category": "cafe", "tags": {}}
        ],
    )
    catalog = load_catalog()
    plain_pc = next(r for r in recommend(plain, catalog) if r.pretext.id == "pest-control").score
    food_pc = next(r for r in recommend(with_food, catalog) if r.pretext.id == "pest-control").score
    assert food_pc > plain_pc
