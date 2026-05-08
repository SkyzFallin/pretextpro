from __future__ import annotations

from datetime import datetime, timezone
from importlib.resources import files

from jinja2 import Environment, FunctionLoader, select_autoescape

from pretextpro import __version__
from pretextpro.core.target import BuildingProfile
from pretextpro.pretext.recommender import Recommendation


def _load_template(name: str) -> str | None:
    if name == "plan.md.j2":
        return files("pretextpro.plan.templates").joinpath("plan.md.j2").read_text(encoding="utf-8")
    return None


def render_plan(
    profile: BuildingProfile,
    recommendations: list[Recommendation],
    selected: Recommendation,
) -> str:
    env = Environment(
        loader=FunctionLoader(_load_template),
        autoescape=select_autoescape(disabled_extensions=("md", "j2"), default=False),
        trim_blocks=True,
        lstrip_blocks=True,
    )
    tpl = env.get_template("plan.md.j2")
    return tpl.render(
        profile=profile,
        recommendations=recommendations,
        selected=selected,
        generated_at=datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        version=__version__,
    )


def write_plan(path: str, text: str) -> None:
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
