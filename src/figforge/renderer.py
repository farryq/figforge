from __future__ import annotations

from pathlib import Path
from typing import Any, Literal

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from .presets import JournalPreset
from .profiler import DataProfile, ErrorMode, aggregate_series

MARKERS = ["o", "s", "^", "D", "v", "P", "X"]


def _pretty_label(col: str) -> str:
    return col.replace("_", " ").strip().title()


def _draw_on_axes(
    ax: plt.Axes,
    rows: list[dict[str, Any]],
    profile: DataProfile,
    preset: JournalPreset,
    *,
    error_mode: ErrorMode = "std",
    title: str | None = None,
    xlabel: str | None = None,
    ylabel: str | None = None,
) -> int:
    series = aggregate_series(rows, profile, error_mode=error_mode)
    series_names = list(series.keys())
    n_series = len(series_names)
    palette = preset.palette

    if profile.recommended_kind == "line":
        for idx, name in enumerate(series_names):
            xs, means, errs = series[name]
            color = palette[idx % len(palette)]
            marker = MARKERS[idx % len(MARKERS)]
            x_arr = np.asarray(xs, dtype=float)
            ax.plot(
                x_arr,
                means,
                label=name if n_series > 1 else None,
                color=color,
                marker=marker,
                markeredgecolor="white",
                markeredgewidth=0.5,
            )
            if np.any(errs > 0):
                ax.fill_between(x_arr, means - errs, means + errs, color=color, alpha=0.16, linewidth=0)

    elif profile.recommended_kind == "bar":
        all_xs: list[Any] = []
        for xs, _, _ in series.values():
            for x in xs:
                if x not in all_xs:
                    all_xs.append(x)
        base_pos = np.arange(len(all_xs), dtype=float)
        total_width = 0.78
        bar_w = total_width / max(1, n_series)

        for idx, name in enumerate(series_names):
            xs, means, errs = series[name]
            lookup = {x: (m, e) for x, m, e in zip(xs, means, errs)}
            y_vals = np.array([lookup.get(x, (0.0, 0.0))[0] for x in all_xs])
            e_vals = np.array([lookup.get(x, (0.0, 0.0))[1] for x in all_xs])
            offset = (idx - (n_series - 1) / 2.0) * bar_w
            color = palette[idx % len(palette)]
            ax.bar(
                base_pos + offset,
                y_vals,
                width=bar_w * 0.92,
                yerr=e_vals if np.any(e_vals > 0) else None,
                capsize=2.5,
                error_kw={"elinewidth": 0.8, "ecolor": "#1f2937"},
                color=color,
                edgecolor="white",
                linewidth=0.5,
                label=name if n_series > 1 else None,
            )
        ax.set_xticks(base_pos)
        ax.set_xticklabels([str(x) for x in all_xs])

    elif profile.recommended_kind == "box":
        all_xs = []
        buckets: dict[Any, list[float]] = {}
        for row in rows:
            x_val = str(row.get(profile.x_col, "")).strip()
            raw_y = row.get(profile.y_col)
            try:
                y_val = float(raw_y)
            except (TypeError, ValueError):
                continue
            if x_val not in buckets:
                all_xs.append(x_val)
                buckets[x_val] = []
            buckets[x_val].append(y_val)
        data = [buckets[x] for x in all_xs]
        bp = ax.boxplot(data, patch_artist=True, widths=0.55)
        for idx, patch in enumerate(bp["boxes"]):
            patch.set_facecolor(palette[idx % len(palette)])
            patch.set_alpha(0.75)
            patch.set_edgecolor("#1f2937")
        for median in bp["medians"]:
            median.set_color("#111827")
            median.set_linewidth(1.2)
        ax.set_xticks(range(1, len(all_xs) + 1))
        ax.set_xticklabels(all_xs)

    else:  # scatter
        for idx, name in enumerate(series_names):
            xs, means, _ = series[name]
            color = palette[idx % len(palette)]
            marker = MARKERS[idx % len(MARKERS)]
            ax.scatter(
                xs,
                means,
                label=name if n_series > 1 else None,
                color=color,
                marker=marker,
                s=preset.marker_size * 5.0,
                edgecolors="white",
                linewidths=0.4,
            )

    ax.set_xlabel(xlabel or _pretty_label(profile.x_col))
    ax.set_ylabel(ylabel or _pretty_label(profile.y_col))
    if title:
        ax.set_title(title, pad=6, fontweight="bold")
    if n_series > 1:
        ax.legend(loc="best")

    return n_series


def render_figure(
    *,
    rows: list[dict[str, Any]],
    profile: DataProfile,
    preset: JournalPreset,
    output_path: str | Path,
    layout: Literal["single", "double"] = "single",
    error_mode: ErrorMode = "std",
    title: str | None = None,
    xlabel: str | None = None,
    ylabel: str | None = None,
) -> tuple[Path, int]:
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    figsize = preset.figsize_inches(layout)

    with plt.rc_context(preset.to_rcparams()):
        fig, ax = plt.subplots(figsize=figsize)
        n_series = _draw_on_axes(
            ax,
            rows,
            profile,
            preset,
            error_mode=error_mode,
            title=title,
            xlabel=xlabel,
            ylabel=ylabel,
        )
        fig.tight_layout(pad=0.6)
        fig.savefig(out, dpi=preset.dpi, bbox_inches="tight")
        plt.close(fig)

    return out, n_series


def render_panel(
    *,
    panels: list[tuple[list[dict[str, Any]], DataProfile, str | None]],
    preset: JournalPreset,
    output_path: str | Path,
    labels: list[str] | None = None,
    error_mode: ErrorMode = "std",
) -> Path:
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    n = len(panels)
    width_in, single_h = preset.figsize_inches("double")
    height_in = round(single_h * 0.62, 4)

    default_labels = [
        chr((ord("A") if preset.panel_label_case == "upper" else ord("a")) + i)
        for i in range(n)
    ]
    panel_labels = labels if labels and len(labels) == n else default_labels

    with plt.rc_context(preset.to_rcparams()):
        fig, axes = plt.subplots(1, n, figsize=(width_in, height_in))
        if n == 1:
            axes = [axes]
        for idx, (ax, (rows, profile, title)) in enumerate(zip(axes, panels)):
            _draw_on_axes(ax, rows, profile, preset, error_mode=error_mode, title=title)
            ax.text(
                -0.14,
                1.08,
                panel_labels[idx],
                transform=ax.transAxes,
                fontsize=preset.title_font_pt + 1.5,
                fontweight="bold",
                va="top",
                ha="left",
            )
        fig.tight_layout(pad=0.9, w_pad=1.6)
        fig.savefig(out, dpi=preset.dpi, bbox_inches="tight")
        plt.close(fig)

    return out


def render_before_after_demo(out_dir: str | Path, preset: JournalPreset) -> tuple[Path, Path, Path]:
    """Generate a realistic benchmark CSV, an ugly default Matplotlib plot, and a Nature-ready figforge plot."""
    from .profiler import load_table, profile_data

    dest = Path(out_dir)
    dest.mkdir(parents=True, exist_ok=True)
    csv_path = dest / "benchmark.csv"

    csv_content = """epoch,method,accuracy,std
1,Baseline,62.4,2.1
2,Baseline,68.9,1.9
3,Baseline,73.1,1.7
4,Baseline,76.2,1.6
5,Baseline,77.8,1.5
6,Baseline,78.5,1.4
1,LoRA-v2,66.1,1.8
2,LoRA-v2,74.3,1.5
3,LoRA-v2,79.8,1.3
4,LoRA-v2,83.2,1.1
5,LoRA-v2,85.0,1.0
6,LoRA-v2,85.9,0.9
1,Ours (Sparse),69.5,1.4
2,Ours (Sparse),78.4,1.2
3,Ours (Sparse),84.6,1.0
4,Ours (Sparse),88.3,0.9
5,Ours (Sparse),90.4,0.8
6,Ours (Sparse),91.7,0.7
"""
    csv_path.write_text(csv_content, encoding="utf-8")

    # 1. Default ugly Matplotlib
    before_path = dest / "before_default_matplotlib.png"
    rows = load_table(csv_path)
    profile = profile_data(rows, str(csv_path))
    series = aggregate_series(rows, profile, error_mode="std")

    plt.rcdefaults()
    fig, ax = plt.subplots()
    for name, (xs, means, _) in series.items():
        ax.plot(xs, means, label=name)
    ax.legend()
    ax.set_title("default matplotlib output")
    fig.savefig(before_path, dpi=150)
    plt.close(fig)

    # 2. Publication-ready figforge output
    after_path = dest / f"after_figforge_{preset.id}.png"
    render_figure(
        rows=rows,
        profile=profile,
        preset=preset,
        output_path=after_path,
        layout="single",
        error_mode="std",
        title="Validation Accuracy vs. Training Epoch",
        xlabel="Epoch",
        ylabel="Top-1 Accuracy (%)",
    )
    return csv_path, before_path, after_path
