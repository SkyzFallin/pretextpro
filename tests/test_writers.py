import json
import zipfile
from pathlib import Path

from pretextpro.core.target import BuildingProfile
from pretextpro.output.bundle import write_bundle
from pretextpro.output.json_writer import to_dict, write_json
from pretextpro.output.markdown_writer import render_plan
from pretextpro.pretext.catalog import load_catalog
from pretextpro.pretext.recommender import recommend


def test_json_and_bundle(tmp_path: Path):
    p = BuildingProfile(address="addr", lat=1.0, lon=2.0, building_tag="office", levels=3)
    recs = recommend(p, load_catalog())
    md = render_plan(p, recs, recs[0])
    data = to_dict(p, recs, recs[0])

    j = tmp_path / "plan.json"
    write_json(str(j), data)
    parsed = json.loads(j.read_text(encoding="utf-8"))
    assert parsed["profile"]["address"] == "addr"
    assert parsed["selected"]["id"] == recs[0].pretext.id
    assert len(parsed["recommendations"]) == len(recs)

    b = tmp_path / "plan.zip"
    write_bundle(str(b), plan_md=md, plan_json=data)
    with zipfile.ZipFile(b) as z:
        names = set(z.namelist())
    assert {"plan.md", "plan.json", "README.txt"}.issubset(names)
