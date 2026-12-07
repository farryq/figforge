from pathlib import Path
import subprocess
import sys

import pytest
from typer.testing import CliRunner

from figforge.cli import app
from figforge.linter import lint_figure_spec
from figforge.presets import PRESETS, get_preset
from figforge.profiler import aggregate_series, load_table, profile_data
from figforge.renderer import render_figure, render_panel
from figforge.repro import export_repro_bundle

runner = CliRunner()


def _write_curve_csv(path: Path) -> Path:
    path.write_text(
        "epoch,method,accuracy,std\n"
        "1,Baseline,62.4,2.1\n"
        "2,Baseline,71.0,1.6\n"
        "3,Baseline,76.5,1.2\n"
        "1,Ours,69.5,1.4\n"
        "2,Ours,81.2,1.0\n"
        "3,Ours,89.4,0.8\n",
        encoding="utf-8",
    )
    return path


def _write_bar_csv(path: Path) -> Path:
    path.write_text(
        "dataset,method,f1\n"
        "MMLU,Baseline,71.2\n"
        "MMLU,Baseline,72.4\n"
        "MMLU,Ours,79.8\n"
        "MMLU,Ours,80.6\n"
        "GSM8K,Baseline,64.1\n"
        "GSM8K,Baseline,65.3\n"
        "GSM8K,Ours,76.5\n"
        "GSM8K,Ours,77.9\n",
        encoding="utf-8",
    )
    return path


def test_presets_dimensions_and_rcparams():
    assert set(PRESETS.keys()) == {"nature", "neurips", "ieee", "acl", "cvpr", "cell", "science", "icml", "dark-slides", "iclr", "pnas", "lancet"}
    dark = get_preset("dark-slides")
    assert dark.dark_mode is True
    assert dark.to_rcparams()["figure.facecolor"] == "#0B1020"
    nature = get_preset("nature")
    w_single, _ = nature.figsize_inches("single")
    w_double, _ = nature.figsize_inches("double")
    assert round(w_single * 25.4, 1) == 89.0
    assert round(w_double * 25.4, 1) == 183.0
    assert nature.to_rcparams()["pdf.fonttype"] == 42

    with pytest.raises(ValueError):
        get_preset("nonexistent_journal")


def test_profiler_and_aggregation(tmp_path: Path):
    csv_file = _write_curve_csv(tmp_path / "curve.csv")
    rows = load_table(csv_file)
    prof = profile_data(rows, str(csv_file))
    assert prof.x_col == "epoch"
    assert prof.y_col == "accuracy"
    assert prof.group_col == "method"
    assert prof.error_col == "std"
    assert prof.recommended_kind == "line"

    series = aggregate_series(rows, prof, error_mode="std")
    assert set(series.keys()) == {"Baseline", "Ours"}
    xs, means, errs = series["Ours"]
    assert xs == [1.0, 2.0, 3.0]
    assert means[-1] == pytest.approx(89.4)
    assert errs[-1] == pytest.approx(0.8)


def test_render_pdf_and_repro_script_executes(tmp_path: Path):
    csv_file = _write_curve_csv(tmp_path / "curve.csv")
    out_pdf = tmp_path / "fig1.pdf"
    preset = get_preset("nature")
    rows = load_table(csv_file)
    prof = profile_data(rows, str(csv_file))

    out, n_series = render_figure(
        rows=rows,
        profile=prof,
        preset=preset,
        output_path=out_pdf,
        layout="single",
        title="Accuracy Curve",
        xlabel="Epoch",
        ylabel="Accuracy (%)",
    )
    assert out.exists() and out.stat().st_size > 1000
    assert n_series == 2

    yaml_p, py_p = export_repro_bundle(
        output_path=out_pdf,
        profile=prof,
        preset=preset,
        layout="single",
        error_mode="std",
        title="Accuracy Curve",
        xlabel="Epoch",
        ylabel="Accuracy (%)",
    )
    assert yaml_p.exists() and py_p.exists()

    # Delete PDF and verify the exported standalone .fig.py reproduces it!
    out_pdf.unlink()
    proc = subprocess.run([sys.executable, str(py_p)], capture_output=True, text=True, check=True)
    assert "Reproduced:" in proc.stdout
    assert out_pdf.exists() and out_pdf.stat().st_size > 1000


def test_panel_stitching_and_compliance_lint(tmp_path: Path):
    c1 = _write_curve_csv(tmp_path / "a.csv")
    c2 = _write_bar_csv(tmp_path / "b.csv")
    preset = get_preset("neurips")

    r1, r2 = load_table(c1), load_table(c2)
    p1, p2 = profile_data(r1, str(c1)), profile_data(r2, str(c2))
    out_svg = tmp_path / "panel.svg"

    render_panel(
        panels=[(r1, p1, "Training"), (r2, p2, "Benchmarks")],
        preset=preset,
        output_path=out_svg,
        labels=["a", "b"],
    )
    assert out_svg.exists() and out_svg.stat().st_size > 2000

    lint_ok = lint_figure_spec(
        preset=preset,
        output_path=out_svg,
        layout="double",
        xlabel="Epoch",
        ylabel="Score",
        series_count=2,
    )
    assert lint_ok.passed is True

    lint_bad = lint_figure_spec(
        preset=preset,
        output_path=tmp_path / "bad.bmp",
        layout="single",
        xlabel="",
        ylabel="Score",
        series_count=2,
    )
    assert lint_bad.passed is False


def test_cli_plot_presets_and_demo(tmp_path: Path):
    res_presets = runner.invoke(app, ["presets"])
    assert res_presets.exit_code == 0
    assert "nature" in res_presets.stdout

    csv_file = _write_bar_csv(tmp_path / "bar.csv")
    out_pdf = tmp_path / "bar.pdf"
    res_plot = runner.invoke(
        app,
        ["plot", str(csv_file), "--style", "ieee", "-o", str(out_pdf), "--strict"],
    )
    assert res_plot.exit_code == 0
    assert out_pdf.exists()

    demo_dir = tmp_path / "demo"
    res_demo = runner.invoke(app, ["demo", "--out-dir", str(demo_dir)])
    assert res_demo.exit_code == 0
    assert (demo_dir / "before_default_matplotlib.png").exists()
    assert (demo_dir / "after_figforge_nature.png").exists()


def test_batch_manifest_renders_multiple_figures(tmp_path: Path):
    c1 = _write_curve_csv(tmp_path / "curve.csv")
    c2 = _write_bar_csv(tmp_path / "bar.csv")
    manifest = tmp_path / "figures.yaml"
    manifest.write_text(
        "figures:\n"
        f"  - data: {c1.name}\n"
        "    output: out/fig_acl.pdf\n"
        "    style: acl\n"
        "    title: ACL Curve\n"
        f"  - data: {c2.name}\n"
        "    output: out/fig_cvpr.svg\n"
        "    style: cvpr\n"
        "    layout: double\n",
        encoding="utf-8",
    )
    res = runner.invoke(app, ["batch", str(manifest)])
    assert res.exit_code == 0
    assert (tmp_path / "out" / "fig_acl.pdf").exists()
    assert (tmp_path / "out" / "fig_cvpr.svg").exists()
