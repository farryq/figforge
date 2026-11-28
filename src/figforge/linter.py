from __future__ import annotations

from pathlib import Path
from typing import Literal
from pydantic import BaseModel

from .presets import JournalPreset


class LintCheck(BaseModel):
    name: str
    status: Literal["pass", "warn", "fail"]
    detail: str


class LintResult(BaseModel):
    preset: str
    output_path: str
    passed: bool
    checks: list[LintCheck]


def lint_figure_spec(
    *,
    preset: JournalPreset,
    output_path: str | Path,
    layout: Literal["single", "double"] = "single",
    xlabel: str | None = None,
    ylabel: str | None = None,
    series_count: int = 1,
) -> LintResult:
    out = Path(output_path)
    ext = out.suffix.lower().lstrip(".")
    checks: list[LintCheck] = []

    # 1. Vector vs raster format check
    if ext in {"pdf", "svg", "eps"}:
        checks.append(
            LintCheck(
                name="vector-format",
                status="pass",
                detail=f"Vector format (.{ext}) preserves crisp typography at any zoom level.",
            )
        )
    elif ext == "png":
        checks.append(
            LintCheck(
                name="vector-format",
                status="warn",
                detail=f"Raster .png exported at {preset.dpi} DPI. Prefer .pdf/.svg for camera-ready LaTeX submissions.",
            )
        )
    else:
        checks.append(
            LintCheck(
                name="vector-format",
                status="fail",
                detail=f"Unsupported or non-publication format '.{ext}'. Use .pdf, .svg, or 600-DPI .png.",
            )
        )

    # 2. Physical width compliance
    width_mm = preset.double_col_mm if layout == "double" else preset.single_col_mm
    checks.append(
        LintCheck(
            name="column-width",
            status="pass",
            detail=f"Exact {preset.id} {layout}-column width ({width_mm:.1f} mm).",
        )
    )

    # 3. Minimum font size compliance
    if preset.tick_font_pt >= preset.min_font_pt:
        checks.append(
            LintCheck(
                name="font-size",
                status="pass",
                detail=f"Base {preset.base_font_pt}pt / tick {preset.tick_font_pt}pt (>= {preset.min_font_pt}pt minimum).",
            )
        )
    else:
        checks.append(
            LintCheck(
                name="font-size",
                status="fail",
                detail=f"Tick font {preset.tick_font_pt}pt is below {preset.id} minimum {preset.min_font_pt}pt.",
            )
        )

    # 4. TrueType font embedding (Type 42)
    rc = preset.to_rcparams()
    if rc.get("pdf.fonttype") == 42:
        checks.append(
            LintCheck(
                name="font-embedding",
                status="pass",
                detail="TrueType font embedding enabled (pdf.fonttype=42; avoids Type 3 bitmap font rejection).",
            )
        )
    else:
        checks.append(
            LintCheck(
                name="font-embedding",
                status="fail",
                detail="pdf.fonttype is not set to 42.",
            )
        )

    # 5. Axis labels
    if xlabel and ylabel:
        checks.append(
            LintCheck(
                name="axis-labels",
                status="pass",
                detail=f"Both X ('{xlabel}') and Y ('{ylabel}') axis labels present.",
            )
        )
    else:
        checks.append(
            LintCheck(
                name="axis-labels",
                status="fail",
                detail="Missing X or Y axis label. Always label axes with units.",
            )
        )

    # 6. Colorblind palette capacity
    if series_count <= len(preset.palette):
        checks.append(
            LintCheck(
                name="colorblind-palette",
                status="pass",
                detail=f"{series_count} series fit within colorblind-safe palette ({len(preset.palette)} distinct colors).",
            )
        )
    else:
        checks.append(
            LintCheck(
                name="colorblind-palette",
                status="warn",
                detail=f"{series_count} series exceed palette size ({len(preset.palette)}); colors will cycle.",
            )
        )

    passed = all(c.status != "fail" for c in checks)
    return LintResult(
        preset=preset.id,
        output_path=str(out),
        passed=passed,
        checks=checks,
    )
