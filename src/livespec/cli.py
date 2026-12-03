"""LiveSpec CLI entrypoint.

Exposes five subcommands:

- ``livespec init``         — scaffold a project and install slash commands
- ``livespec change new``   — start a brownfield delta proposal
- ``livespec drift-check``  — verify that spec and code are still aligned
- ``livespec sync``         — merge an approved delta into the specs tree
- ``livespec status``       — human-readable summary of the project state
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Optional

import typer
from rich.console import Console

from livespec import init as _init
from livespec import paths as p
from livespec.delta import sync as _sync
from livespec.delta.new import scaffold_change
from livespec.drift.report import DriftReport
from livespec.drift.runner import run_drift_check

app = typer.Typer(
    help="LiveSpec: an integrated spec-driven development framework.",
    add_completion=False,
    no_args_is_help=True,
)

change_app = typer.Typer(help="Brownfield delta workflow.", no_args_is_help=True)
app.add_typer(change_app, name="change")

console = Console()
err_console = Console(stderr=True)


@app.command()
def init(
    agent: str = typer.Option(
        "cursor",
        "--agent",
        "-a",
        help=f"Target agent. One of: {', '.join(_init.SUPPORTED_AGENTS)}",
    ),
    path: Path = typer.Option(
        Path.cwd(),
        "--path",
        "-p",
        help="Project root to initialize.",
    ),
    force: bool = typer.Option(
        False,
        "--force",
        help="Overwrite existing template files.",
    ),
) -> None:
    """Scaffold .livespec/ and install slash commands for the chosen agent."""
    try:
        created = _init.run(agent=agent, path=path, force=force)
    except _init.InitError as exc:
        err_console.print(f"[red]livespec init failed:[/] {exc}")
        raise typer.Exit(code=2) from exc

    console.print(
        f"[green]Initialized LiveSpec project[/] at [bold]{path}[/] for agent [bold]{agent}[/]"
    )
    if created:
        console.print(f"Created {len(created)} file(s):")
        for f in created:
            console.print(f"  [dim]{f}[/]")
    else:
        console.print("[yellow]No files created (all templates already existed).[/]")


@change_app.command("new")
def change_new(
    slug: str = typer.Argument(..., help="Kebab-case identifier for the change."),
    path: Path = typer.Option(
        Path.cwd(),
        "--path",
        "-p",
        help="Project root of the LiveSpec-managed repo.",
    ),
    force: bool = typer.Option(False, "--force", help="Overwrite existing files."),
) -> None:
    """Scaffold .livespec/changes/<slug>/ with proposal / delta / migration templates."""
    if not p.is_livespec_project(path):
        err_console.print(
            f"[red]{path} is not a LiveSpec project.[/] Run [bold]livespec init[/] first."
        )
        raise typer.Exit(code=2)

    created = scaffold_change(project_root=path, slug=slug, force=force)
    console.print(
        f"[green]Created delta scaffold[/] [bold]{slug}[/] "
        f"under [bold]{p.change_dir(path, slug)}[/]"
    )
    for f in created:
        console.print(f"  [dim]{f}[/]")


@app.command("drift-check")
def drift_check(
    project_root: Path = typer.Option(
        Path.cwd(),
        "--project-root",
        "-p",
        help="Project root to scan.",
    ),
    scope: str = typer.Option(
        "specs",
        "--scope",
        "-s",
        help="Which spec sources to consider: 'specs', 'changes', or 'all'.",
    ),
    fail_on_drift: bool = typer.Option(
        True,
        "--fail-on-drift/--no-fail-on-drift",
        help="Exit non-zero when any REQ is drifted or orphaned.",
    ),
    output_format: str = typer.Option(
        "markdown",
        "--format",
        "-f",
        help="Output format: 'markdown' or 'json'.",
    ),
    write_report: bool = typer.Option(
        False,
        "--write-report/--no-write-report",
        help="Also write the report to each spec's drift-report.md.",
    ),
) -> None:
    """Deterministic drift detection over specs/ and/or changes/."""
    if not p.is_livespec_project(project_root):
        err_console.print(
            f"[red]{project_root} is not a LiveSpec project.[/] Run [bold]livespec init[/] first."
        )
        raise typer.Exit(code=2)

    if scope not in {"specs", "changes", "all"}:
        err_console.print(f"[red]invalid --scope {scope!r}[/]")
        raise typer.Exit(code=2)

    report: DriftReport = run_drift_check(project_root=project_root, scope=scope)

    if output_format == "json":
        console.print_json(json.dumps(report.to_dict(), indent=2))
    elif output_format == "markdown":
        console.print(report.to_markdown())
    else:
        err_console.print(f"[red]unknown --format {output_format!r}[/]")
        raise typer.Exit(code=2)

    if write_report:
        report.write_per_spec_reports(project_root)

    if fail_on_drift and report.has_drift():
        raise typer.Exit(code=1)


@app.command()
def sync(
    change_slug: str = typer.Argument(..., help="Delta slug to sync into specs/."),
    project_root: Path = typer.Option(
        Path.cwd(),
        "--project-root",
        "-p",
        help="Project root of the LiveSpec-managed repo.",
    ),
    target_spec: Optional[str] = typer.Option(
        None,
        "--target",
        "-t",
        help=(
            "Existing spec slug to sync into. If omitted, applies to every existing spec "
            "and only the first matching spec is used."
        ),
    ),
    dry_run: bool = typer.Option(False, "--dry-run", help="Preview without writing."),
) -> None:
    """Merge an approved delta into .livespec/specs/ (OpenSpec-inspired)."""
    if not p.is_livespec_project(project_root):
        err_console.print(
            f"[red]{project_root} is not a LiveSpec project.[/] Run [bold]livespec init[/] first."
        )
        raise typer.Exit(code=2)

    try:
        result = _sync.sync_change(
            project_root=project_root,
            change_slug=change_slug,
            target_spec=target_spec,
            dry_run=dry_run,
        )
    except _sync.SyncError as exc:
        err_console.print(f"[red]livespec sync failed:[/] {exc}")
        raise typer.Exit(code=2) from exc

    verb = "would apply" if dry_run else "applied"
    console.print(
        f"[green]{verb} delta[/] [bold]{change_slug}[/] "
        f"to spec [bold]{result.target_spec}[/]"
    )
    for action in result.actions:
        console.print(f"  [dim]{action}[/]")


@app.command()
def status(
    project_root: Path = typer.Option(
        Path.cwd(),
        "--project-root",
        "-p",
        help="Project root of the LiveSpec-managed repo.",
    ),
) -> None:
    """Print a human-readable summary of the LiveSpec project."""
    if not p.is_livespec_project(project_root):
        err_console.print(f"[red]{project_root} is not a LiveSpec project.[/]")
        raise typer.Exit(code=2)

    specs = sorted(p.specs_dir(project_root).glob("*"))
    changes = sorted(p.changes_dir(project_root).glob("*"))
    constitution = p.constitution_path(project_root)

    console.print(f"[bold]LiveSpec project:[/] {project_root}")
    console.print(
        f"  constitution: {'present' if constitution.exists() else '[yellow]missing[/]'}"
    )
    console.print(f"  specs:   {len(specs)}")
    for s in specs:
        console.print(f"    - {s.name}")
    console.print(f"  changes: {len(changes)}")
    for c in changes:
        console.print(f"    - {c.name}")


if __name__ == "__main__":
    app()
