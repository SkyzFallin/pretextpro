from __future__ import annotations

from pathlib import Path
from typing import Optional

import typer
from rich.console import Console
from rich.table import Table

from pretextpro import __version__
from pretextpro.core.orchestrator import run
from pretextpro.output.bundle import write_bundle
from pretextpro.output.json_writer import to_dict, write_json
from pretextpro.output.markdown_writer import render_plan, write_plan
from pretextpro.pretext.catalog import load_catalog

app = typer.Typer(
    add_completion=False,
    help="OSINT building profiler and pretext-recommendation scaffold for "
    "authorized red-team pre-engagement planning.",
)


@app.command()
def main(
    target: Optional[str] = typer.Argument(None, help="Address or 'Company, City'"),
    pretext: Optional[str] = typer.Option(
        None, "--pretext", help="Force pretext id (see --list-pretexts)"
    ),
    suggest_only: bool = typer.Option(
        False, "--suggest-only", help="Print recommendations and exit (no plan output)"
    ),
    list_pretexts: bool = typer.Option(
        False, "--list-pretexts", help="Print catalog and exit"
    ),
    output: Path = typer.Option(
        Path("plan.md"), "-o", "--output", help="Markdown plan output path"
    ),
    json_path: Optional[Path] = typer.Option(None, "--json", help="Also write JSON"),
    bundle_path: Optional[Path] = typer.Option(
        None, "--bundle", help="Write evidence bundle ZIP"
    ),
    verbose: bool = typer.Option(False, "-v", "--verbose"),
    no_color: bool = typer.Option(False, "--no-color"),
    version: bool = typer.Option(False, "--version", help="Print version and exit"),
) -> None:
    console = Console(no_color=no_color, highlight=False)

    if version:
        console.print(f"pretextpro {__version__}")
        raise typer.Exit()

    if list_pretexts:
        catalog = load_catalog()
        t = Table(title="Pretext catalog")
        t.add_column("id")
        t.add_column("name")
        t.add_column("base")
        t.add_column("summary")
        for p in catalog:
            t.add_row(p.id, p.name, str(p.base_score), p.summary)
        console.print(t)
        raise typer.Exit()

    if not target:
        console.print("[red]error:[/] target is required (address or 'Company, City')")
        raise typer.Exit(code=2)

    if verbose:
        console.print(f"[dim]geocoding:[/] {target}")
    result = run(target, force_pretext=pretext)

    if verbose:
        console.print(
            f"[dim]profile:[/] osm={result.profile.osm_type}/{result.profile.osm_id} "
            f"levels={result.profile.levels} tenants={len(result.profile.tenant_pois)}"
        )

    t = Table(title="Pretext recommendations")
    t.add_column("rank")
    t.add_column("id")
    t.add_column("name")
    t.add_column("score", justify="right")
    for i, r in enumerate(result.recommendations, 1):
        marker = " *" if r.pretext.id == result.selected.pretext.id else ""
        t.add_row(str(i), r.pretext.id + marker, r.pretext.name, str(r.score))
    console.print(t)
    console.print(f"Selected: [bold]{result.selected.pretext.name}[/]")

    if suggest_only:
        raise typer.Exit()

    md = render_plan(result.profile, result.recommendations, result.selected)
    write_plan(str(output), md)
    console.print(f"[green]wrote[/] {output}")

    data = to_dict(result.profile, result.recommendations, result.selected)
    if json_path:
        write_json(str(json_path), data)
        console.print(f"[green]wrote[/] {json_path}")

    if bundle_path:
        write_bundle(str(bundle_path), plan_md=md, plan_json=data)
        console.print(f"[green]wrote[/] {bundle_path}")
