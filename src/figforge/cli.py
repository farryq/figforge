from __future__ import annotations

from pathlib import Path
from typing import Literal, Optional

import yaml
import typer
from rich.console import Console
from rich.table import Table

from . import __version__
from .linter import lint_figure_spec
from .presets import PRESETS, get_preset
from .profiler import ChartKind, ErrorMode, load_table, profile_data
from .renderer import render_before_after_demo, render_figure, render_panel
from .repro import export_repro_bundle

app = typer.Typer(
    name="figforge",
    help="Turn messy experiment CSVs into Nature / NeurIPS / IEEE-ready publication figures in one command.",
    add_completion=False,
)
console = Console()


def _print_lint(result) -> None:
    table = Table(title=f"Compliance Checklist ({result.preset})", show_header=True)
    table.add_column("Check", style="bold")
    table.add_column("Status", justify="center")
    table.add_column("Detail")
    for c in result.checks:
        badge = (
            "[green]PASS[/green]"
            if c.status == "pass"
            else "[yellow]WARN[/yellow]"
            if c.status == "warn"
            else "[red]FAIL[/red]"
        )
        table.add_row(c.name, badge, c.detail)
    console.print(table)


@app.command()
def plot(
    data: Path = typer.Argument(..., help="Input CSV, TSV, or JSONL experiment data file."),
    style: str = typer.Option("nature", "--style", "-s", help="Journal preset: nature | neurips | ieee"),
    output: Path = typer.Option(Path("figure.pdf"), "--output", "-o", help="Output figure path (.pdf, .svg, .png)"),
    layout: Literal["single", "double"] = typer.Option("single", "--layout", "-l", help="Column layout: single | double"),
    kind: Optional[ChartKind] = typer.Option(None, "--kind", "-k", help="Override chart type: line | bar | box | scatter"),
    x: Optional[str] = typer.Option(None, "--x", help="X-axis column name"),
    y: Optional[str] = typer.Option(None, "--y", help="Y-axis column name"),
    group: Optional[str] = typer.Option(None, "--group", "-g", help="Series grouping column name"),
    error: Optional[str] = typer.Option(None, "--error", "-e", help="Explicit error bar column name"),
    error_mode: ErrorMode = typer.Option("std", "--error-mode", help="Error aggregation: std | ci95 | none"),
    title: Optional[str] = typer.Option(None, "--title", "-t", help="Optional figure title"),
    xlabel: Optional[str] = typer.Option(None, "--xlabel", help="Custom X-axis label"),
    ylabel: Optional[str] = typer.Option(None, "--ylabel", help="Custom Y-axis label"),
    repro: bool = typer.Option(True, "--repro/--no-repro", help="Export reproducible .fig.yaml and .fig.py"),
    strict: bool = typer.Option(False, "--strict", help="Exit with code 1 if any compliance lint check fails"),
) -> None:
    """Forge a publication-ready figure from a CSV/TSV/JSONL file."""
    preset = get_preset(style)
    rows = load_table(data)
    profile = profile_data(rows, str(data), x=x, y=y, group=group, error=error, kind=kind)

    x_lbl = xlabel or profile.x_col.replace("_", " ").title()
    y_lbl = ylabel or profile.y_col.replace("_", " ").title()

    out_path, n_series = render_figure(
        rows=rows,
        profile=profile,
        preset=preset,
        output_path=output,
        layout=layout,
        error_mode=error_mode,
        title=title,
        xlabel=x_lbl,
        ylabel=y_lbl,
    )

    console.print(
        f"[green]✓[/green] Forged [bold]{out_path}[/bold] "
        f"({preset.id} · {layout}-col · {profile.recommended_kind} · {n_series} series)"
    )

    if repro:
        yaml_p, py_p = export_repro_bundle(
            output_path=out_path,
            profile=profile,
            preset=preset,
            layout=layout,
            error_mode=error_mode,
            title=title,
            xlabel=x_lbl,
            ylabel=y_lbl,
        )
        console.print(f"[cyan]↺[/cyan] Repro bundle: {yaml_p.name}, {py_p.name}")

    lint_res = lint_figure_spec(
        preset=preset,
        output_path=out_path,
        layout=layout,
        xlabel=x_lbl,
        ylabel=y_lbl,
        series_count=n_series,
    )
    _print_lint(lint_res)
    if strict and not lint_res.passed:
        raise typer.Exit(code=1)


@app.command()
def panel(
    files: list[Path] = typer.Argument(..., help="2 or more CSV/TSV/JSONL files to stitch into sub-panels."),
    style: str = typer.Option("nature", "--style", "-s", help="Journal preset: nature | neurips | ieee"),
    output: Path = typer.Option(Path("panel.pdf"), "--output", "-o", help="Output multi-panel figure path"),
    labels: Optional[str] = typer.Option(None, "--labels", help="Comma-separated panel labels (e.g. a,b,c)"),
    error_mode: ErrorMode = typer.Option("std", "--error-mode", help="Error aggregation: std | ci95 | none"),
) -> None:
    """Stitch multiple experiment datasets into an aligned multi-panel (a/b/c) figure."""
    preset = get_preset(style)
    panel_specs = []
    for f in files:
        rows = load_table(f)
        profile = profile_data(rows, str(f))
        panel_specs.append((rows, profile, f.stem.replace("_", " ").title()))

    label_list = [s.strip() for s in labels.split(",")] if labels else None
    out_path = render_panel(
        panels=panel_specs,
        preset=preset,
        output_path=output,
        labels=label_list,
        error_mode=error_mode,
    )
    console.print(f"[green]✓[/green] Forged {len(files)}-panel figure: [bold]{out_path}[/bold]")


@app.command()
def presets() -> None:
    """List built-in journal and conference typography presets."""
    table = Table(title="Built-in Publication Presets")
    table.add_column("ID", style="bold cyan")
    table.add_column("Single / Double Col")
    table.add_column("Font (Base / Tick)")
    table.add_column("DPI")
    table.add_column("Palette")
    for p in PRESETS.values():
        table.add_row(
            p.id,
            f"{p.single_col_mm} mm / {p.double_col_mm} mm",
            f"{p.font_family} ({p.base_font_pt}pt / {p.tick_font_pt}pt)",
            str(p.dpi),
            f"{len(p.palette)} colors",
        )
    console.print(table)


@app.command()
def demo(
    out_dir: Path = typer.Option(Path("demo_out"), "--out-dir", help="Directory to write Before/After demo files"),
    style: str = typer.Option("nature", "--style", "-s", help="Journal preset for the 'After' figure"),
) -> None:
    """Generate a Before (Default Matplotlib) vs After (figforge) comparison."""
    preset = get_preset(style)
    csv_p, before_p, after_p = render_before_after_demo(out_dir, preset)
    console.print(f"[green]✓[/green] Demo data:   {csv_p}")
    console.print(f"[yellow]•[/yellow] Before plot: {before_p}")
    console.print(f"[green]★[/green] After plot:  {after_p} ({preset.id}, {preset.dpi} DPI)")


@app.command()
def batch(
    manifest: Path = typer.Argument(..., help="YAML manifest describing multiple figures to render."),
    default_style: str = typer.Option("nature", "--style", "-s", help="Default preset if not specified per figure"),
) -> None:
    """Batch-render all figures for a paper from a single YAML manifest."""
    if not manifest.exists():
        console.print(f"[red]Manifest not found:[/red] {manifest}")
        raise typer.Exit(code=1)

    spec = yaml.safe_load(manifest.read_text(encoding="utf-8")) or {}
    figures = spec.get("figures", [])
    if not figures:
        console.print("[yellow]No figures listed under 'figures:' in manifest.[/yellow]")
        raise typer.Exit(code=1)

    base_dir = manifest.parent
    for idx, item in enumerate(figures, start=1):
        data_path = (base_dir / item["data"]).resolve() if not Path(item["data"]).is_absolute() else Path(item["data"])
        out_path = (base_dir / item["output"]).resolve() if not Path(item["output"]).is_absolute() else Path(item["output"])
        preset = get_preset(item.get("style", default_style))
        layout = item.get("layout", "single")
        rows = load_table(data_path)
        profile = profile_data(
            rows,
            str(data_path),
            x=item.get("x"),
            y=item.get("y"),
            group=item.get("group"),
            error=item.get("error"),
            kind=item.get("kind"),
        )
        render_figure(
            rows=rows,
            profile=profile,
            preset=preset,
            output_path=out_path,
            layout=layout,
            error_mode=item.get("error_mode", "std"),
            title=item.get("title"),
            xlabel=item.get("xlabel"),
            ylabel=item.get("ylabel"),
        )
        console.print(f"[green]✓[/green] [{idx}/{len(figures)}] Forged [bold]{out_path}[/bold] ({preset.id})")


@app.command()
def version() -> None:
    """Print figforge version."""
    console.print(f"figforge {__version__}")


if __name__ == "__main__":
    app()
