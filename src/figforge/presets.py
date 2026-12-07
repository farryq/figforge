from __future__ import annotations

from typing import Literal
from pydantic import BaseModel, Field

MM_PER_INCH = 25.4


class JournalPreset(BaseModel):
    """Exact typographic and layout specification for a target journal or conference."""

    id: str
    display_name: str
    single_col_mm: float = Field(gt=20)
    double_col_mm: float = Field(gt=40)
    aspect_ratio: float = Field(default=0.72, gt=0.2, lt=2.5)
    font_family: str = "DejaVu Sans"
    base_font_pt: float = Field(ge=6.0, le=12.0)
    title_font_pt: float = Field(ge=6.0, le=14.0)
    tick_font_pt: float = Field(ge=5.5, le=11.0)
    legend_font_pt: float = Field(ge=5.5, le=11.0)
    line_width: float = Field(default=1.4, gt=0.3)
    axis_line_width: float = Field(default=0.75, gt=0.2)
    marker_size: float = Field(default=4.5, gt=1.0)
    dpi: int = Field(default=600, ge=300)
    palette: list[str]
    grid: bool = True
    despine_top_right: bool = True
    panel_label_case: Literal["lower", "upper"] = "lower"
    min_font_pt: float = 6.0
    dark_mode: bool = False
    preferred_formats: list[str] = Field(default_factory=lambda: ["pdf", "svg", "eps"])

    def figsize_inches(self, layout: Literal["single", "double"] = "single") -> tuple[float, float]:
        width_mm = self.double_col_mm if layout == "double" else self.single_col_mm
        width_in = width_mm / MM_PER_INCH
        height_in = width_in * self.aspect_ratio
        return (round(width_in, 4), round(height_in, 4))

    def to_rcparams(self) -> dict[str, object]:
        params: dict[str, object] = {
            "font.family": self.font_family,
            "font.size": self.base_font_pt,
            "axes.titlesize": self.title_font_pt,
            "axes.labelsize": self.base_font_pt,
            "axes.linewidth": self.axis_line_width,
            "xtick.labelsize": self.tick_font_pt,
            "ytick.labelsize": self.tick_font_pt,
            "xtick.major.width": self.axis_line_width,
            "ytick.major.width": self.axis_line_width,
            "xtick.direction": "out",
            "ytick.direction": "out",
            "legend.fontsize": self.legend_font_pt,
            "legend.frameon": False,
            "lines.linewidth": self.line_width,
            "lines.markersize": self.marker_size,
            "figure.dpi": self.dpi,
            "savefig.dpi": self.dpi,
            "pdf.fonttype": 42,
            "ps.fonttype": 42,
            "svg.fonttype": "none",
            "axes.spines.top": not self.despine_top_right,
            "axes.spines.right": not self.despine_top_right,
            "axes.grid": self.grid,
            "grid.alpha": 0.25,
            "grid.linewidth": 0.5,
            "grid.linestyle": "--",
        }
        if self.dark_mode:
            params.update(
                {
                    "figure.facecolor": "#0B1020",
                    "axes.facecolor": "#111827",
                    "savefig.facecolor": "#0B1020",
                    "text.color": "#F3F4F6",
                    "axes.labelcolor": "#E5E7EB",
                    "axes.edgecolor": "#4B5563",
                    "xtick.color": "#D1D5DB",
                    "ytick.color": "#D1D5DB",
                    "grid.color": "#374151",
                }
            )
        return params


# Okabe-Ito colorblind-safe palette (Nature / Science gold standard)
OKABE_ITO = [
    "#0072B2",  # Blue
    "#D55E00",  # Vermilion
    "#009E73",  # Bluish green
    "#CC79A7",  # Reddish purple
    "#E69F00",  # Orange
    "#56B4E9",  # Sky blue
    "#333333",  # Charcoal
]

# High-contrast ML conference palette (NeurIPS / ICML)
NEURIPS_PALETTE = [
    "#2563EB",
    "#DC2626",
    "#059669",
    "#7C3AED",
    "#D97706",
    "#0891B2",
    "#475569",
]

# Print & grayscale friendly IEEE palette
IEEE_PALETTE = [
    "#1B365D",
    "#B91C1C",
    "#15803D",
    "#6D28D9",
    "#B45309",
    "#0F766E",
    "#1F2937",
]

PRESETS: dict[str, JournalPreset] = {
    "nature": JournalPreset(
        id="nature",
        display_name="Nature (89mm / 183mm, 7pt, Okabe-Ito)",
        single_col_mm=89.0,
        double_col_mm=183.0,
        aspect_ratio=0.72,
        font_family="DejaVu Sans",
        base_font_pt=7.0,
        title_font_pt=8.0,
        tick_font_pt=6.5,
        legend_font_pt=6.5,
        line_width=1.25,
        axis_line_width=0.7,
        marker_size=4.0,
        dpi=600,
        palette=OKABE_ITO,
        grid=False,
        despine_top_right=True,
        panel_label_case="lower",
        min_font_pt=6.0,
    ),
    "neurips": JournalPreset(
        id="neurips",
        display_name="NeurIPS / ICML (139.7mm full / 68mm half, 9pt)",
        single_col_mm=68.0,
        double_col_mm=139.7,
        aspect_ratio=0.68,
        font_family="DejaVu Sans",
        base_font_pt=9.0,
        title_font_pt=9.5,
        tick_font_pt=8.0,
        legend_font_pt=8.0,
        line_width=1.6,
        axis_line_width=0.8,
        marker_size=4.5,
        dpi=600,
        palette=NEURIPS_PALETTE,
        grid=True,
        despine_top_right=True,
        panel_label_case="lower",
        min_font_pt=7.0,
    ),
    "ieee": JournalPreset(
        id="ieee",
        display_name="IEEE Transactions (88.9mm / 181.9mm, 8pt)",
        single_col_mm=88.9,
        double_col_mm=181.9,
        aspect_ratio=0.70,
        font_family="DejaVu Serif",
        base_font_pt=8.0,
        title_font_pt=8.5,
        tick_font_pt=7.5,
        legend_font_pt=7.5,
        line_width=1.35,
        axis_line_width=0.75,
        marker_size=4.2,
        dpi=600,
        palette=IEEE_PALETTE,
        grid=True,
        despine_top_right=False,
        panel_label_case="upper",
        min_font_pt=7.0,
    ),
    "acl": JournalPreset(
        id="acl",
        display_name="ACL / EMNLP (77mm / 160mm, 8pt)",
        single_col_mm=77.0,
        double_col_mm=160.0,
        aspect_ratio=0.68,
        font_family="DejaVu Sans",
        base_font_pt=8.0,
        title_font_pt=8.5,
        tick_font_pt=7.5,
        legend_font_pt=7.5,
        line_width=1.45,
        axis_line_width=0.75,
        marker_size=4.2,
        dpi=600,
        palette=NEURIPS_PALETTE,
        grid=True,
        despine_top_right=True,
        panel_label_case="lower",
        min_font_pt=6.5,
    ),
    "cvpr": JournalPreset(
        id="cvpr",
        display_name="CVPR / ICCV / ECCV (82.5mm / 174mm, 8.5pt)",
        single_col_mm=82.5,
        double_col_mm=174.0,
        aspect_ratio=0.68,
        font_family="DejaVu Sans",
        base_font_pt=8.5,
        title_font_pt=9.0,
        tick_font_pt=7.5,
        legend_font_pt=7.5,
        line_width=1.5,
        axis_line_width=0.8,
        marker_size=4.4,
        dpi=600,
        palette=NEURIPS_PALETTE,
        grid=True,
        despine_top_right=True,
        panel_label_case="lower",
        min_font_pt=7.0,
    ),
    "cell": JournalPreset(
        id="cell",
        display_name="Cell Press (85mm / 174mm, 7pt, Okabe-Ito)",
        single_col_mm=85.0,
        double_col_mm=174.0,
        aspect_ratio=0.72,
        font_family="DejaVu Sans",
        base_font_pt=7.0,
        title_font_pt=8.0,
        tick_font_pt=6.5,
        legend_font_pt=6.5,
        line_width=1.25,
        axis_line_width=0.7,
        marker_size=4.0,
        dpi=600,
        palette=OKABE_ITO,
        grid=False,
        despine_top_right=True,
        panel_label_case="upper",
        min_font_pt=6.0,
    ),
    "science": JournalPreset(
        id="science",
        display_name="Science AAAS (55mm / 120mm, 7pt, Okabe-Ito)",
        single_col_mm=55.0,
        double_col_mm=120.0,
        aspect_ratio=0.74,
        font_family="DejaVu Sans",
        base_font_pt=7.0,
        title_font_pt=7.5,
        tick_font_pt=6.0,
        legend_font_pt=6.0,
        line_width=1.2,
        axis_line_width=0.65,
        marker_size=3.8,
        dpi=600,
        palette=OKABE_ITO,
        grid=False,
        despine_top_right=True,
        panel_label_case="upper",
        min_font_pt=6.0,
    ),
    "icml": JournalPreset(
        id="icml",
        display_name="ICML (82.5mm / 171mm, 8.5pt)",
        single_col_mm=82.5,
        double_col_mm=171.0,
        aspect_ratio=0.68,
        font_family="DejaVu Sans",
        base_font_pt=8.5,
        title_font_pt=9.0,
        tick_font_pt=7.5,
        legend_font_pt=7.5,
        line_width=1.5,
        axis_line_width=0.8,
        marker_size=4.3,
        dpi=600,
        palette=NEURIPS_PALETTE,
        grid=True,
        despine_top_right=True,
        panel_label_case="lower",
        min_font_pt=7.0,
    ),
    "dark-slides": JournalPreset(
        id="dark-slides",
        display_name="Dark Presentation Slides (16:9 Talk / Defense Deck, 11pt)",
        single_col_mm=160.0,
        double_col_mm=254.0,
        aspect_ratio=0.58,
        font_family="DejaVu Sans",
        base_font_pt=11.0,
        title_font_pt=13.0,
        tick_font_pt=10.0,
        legend_font_pt=10.0,
        line_width=2.0,
        axis_line_width=1.0,
        marker_size=6.0,
        dpi=300,
        palette=["#38BDF8", "#F97316", "#34D399", "#C084FC", "#FACC15", "#FB7185", "#94A3B8"],
        grid=True,
        despine_top_right=True,
        panel_label_case="upper",
        min_font_pt=9.0,
        dark_mode=True,
        preferred_formats=["png", "svg", "pdf"],
    ),
    "iclr": JournalPreset(
        id="iclr",
        display_name="ICLR (139.7mm textwidth, 9pt)",
        single_col_mm=139.7,
        double_col_mm=139.7,
        aspect_ratio=0.62,
        font_family="DejaVu Sans",
        base_font_pt=9.0,
        title_font_pt=9.5,
        tick_font_pt=8.0,
        legend_font_pt=8.0,
        line_width=1.55,
        axis_line_width=0.8,
        marker_size=4.5,
        dpi=600,
        palette=NEURIPS_PALETTE,
        grid=True,
        despine_top_right=True,
        panel_label_case="lower",
        min_font_pt=7.0,
    ),
    "pnas": JournalPreset(
        id="pnas",
        display_name="PNAS (87mm / 178mm, 7.5pt, Okabe-Ito)",
        single_col_mm=87.0,
        double_col_mm=178.0,
        aspect_ratio=0.72,
        font_family="DejaVu Sans",
        base_font_pt=7.5,
        title_font_pt=8.0,
        tick_font_pt=6.5,
        legend_font_pt=6.5,
        line_width=1.25,
        axis_line_width=0.7,
        marker_size=4.0,
        dpi=600,
        palette=OKABE_ITO,
        grid=False,
        despine_top_right=True,
        panel_label_case="upper",
        min_font_pt=6.0,
    ),
    "lancet": JournalPreset(
        id="lancet",
        display_name="The Lancet (75mm / 154mm, 7.5pt, Okabe-Ito)",
        single_col_mm=75.0,
        double_col_mm=154.0,
        aspect_ratio=0.74,
        font_family="DejaVu Sans",
        base_font_pt=7.5,
        title_font_pt=8.0,
        tick_font_pt=6.5,
        legend_font_pt=6.5,
        line_width=1.25,
        axis_line_width=0.7,
        marker_size=3.8,
        dpi=600,
        palette=OKABE_ITO,
        grid=False,
        despine_top_right=True,
        panel_label_case="upper",
        min_font_pt=6.0,
    ),
}


def get_preset(name: str) -> JournalPreset:
    key = name.strip().lower()
    if key not in PRESETS:
        supported = ", ".join(sorted(PRESETS.keys()))
        raise ValueError(f"Unknown preset '{name}'. Available presets: {supported}")
    return PRESETS[key]
