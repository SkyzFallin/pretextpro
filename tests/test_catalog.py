from pretextpro.pretext.catalog import load_catalog


def test_catalog_loads():
    cat = load_catalog()
    ids = {p.id for p in cat}
    assert ids == {
        "printer-repair", "hvac", "isp", "telecom",
        "pest-control", "fls", "janitorial", "courier", "vending",
    }


def test_catalog_entries_have_required_fields():
    for p in load_catalog():
        assert p.id and p.name and p.summary
        assert isinstance(p.base_score, int)
        assert isinstance(p.signals, list)
