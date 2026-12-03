"""figforge — Turn messy experiment CSVs into publication-ready figures."""

from .linter import LintResult, lint_figure_spec
from .presets import PRESETS, JournalPreset, get_preset
from .profiler import DataProfile, load_table, profile_data
from .renderer import render_figure, render_panel
from .repro import export_repro_bundle

__all__ = [
    "PRESETS",
    "DataProfile",
    "JournalPreset",
    "LintResult",
    "export_repro_bundle",
    "get_preset",
    "lint_figure_spec",
    "load_table",
    "profile_data",
    "render_figure",
    "render_panel",
]
__version__ = "0.3.0"
