<div align="center">

# 🎨 figforge

**Turn messy experiment CSVs into Nature / NeurIPS / IEEE-ready publication figures in one command — no plotting code, no style tweaking, 100% reproducible.**

[![CI](https://github.com/farryq/figforge/actions/workflows/ci.yml/badge.svg)](https://github.com/farryq/figforge/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python >= 3.11](https://img.shields.io/badge/Python-%3E%3D3.11-3776AB?logo=python&logoColor=white)](https://python.org)
[![100% Local](https://img.shields.io/badge/Privacy-100%25%20Local%20%C2%B7%20Zero%20Cloud-16a34a)](#reproducibility)

[English](README.md) · [简体中文](README_CN.md) · [Quick Start](#quick-start-30-seconds) · [Presets](#built-in-journal-presets) · [Panel Stitching](#multi-panel-figures) · [Roadmap](#roadmap)

</div>

---

## Before vs. After (Same CSV, 1 Command)

| Default Matplotlib *(~2–3 hours of manual tweaking)* | `figforge plot benchmark.csv --style nature` *(1 command, 2 seconds)* |
| :---: | :---: |
| <img src="assets/before_default_matplotlib.png" alt="Default Matplotlib output" width="400"/> | <img src="assets/after_figforge_nature.png" alt="figforge Nature-ready output" width="400"/> |

### Multi-Panel Camera-Ready Stitching (`figforge panel`)

<p align="center">
  <img src="assets/panel_neurips.png" alt="figforge NeurIPS multi-panel figure with aligned a/b labels" width="760"/>
</p>

---

## Why `figforge`?

Every ML and scientific researcher spends hours before camera-ready deadlines adjusting figure widths to 89 mm, shrinking fonts to 7 pt, switching to colorblind-safe palettes, computing mean ± std / 95% CI, stitching `(a)/(b)/(c)` sub-panels, and exporting Type-42 embedded vector PDFs.

| Capability | `figforge` | Matplotlib / Seaborn | SciencePlots | Excel / GraphPad / Origin |
| :--- | :---: | :---: | :---: | :---: |
| 1-command CSV/TSV/JSONL → publication PDF/SVG | ✅ | ❌ (80+ lines) | ❌ | ❌ (manual GUI) |
| Auto column profiling + mean ± std / 95% CI | ✅ | ❌ | ❌ | Partial |
| Exact Nature / NeurIPS / IEEE mm widths & Type-42 fonts | ✅ | Manual | Partial | Manual |
| Multi-panel `(a)/(b)/(c)` auto-alignment (`panel`) | ✅ | Manual | ❌ | Manual |
| Camera-ready compliance lint checklist (`--strict`) | ✅ | ❌ | ❌ | ❌ |
| Auto-exports standalone reproducible `.fig.py` + `.fig.yaml` | ✅ | Manual | Manual | ❌ |

---

## Quick Start (30 Seconds)

```bash
# Install from source or run via uv
pip install git+https://github.com/farryq/figforge.git

# 1. Generate a Before/After comparison immediately (no data needed)
figforge demo

# 2. Forge a Nature single-column vector PDF + reproducible .fig.py script
figforge plot examples/training_curve.csv --style nature -o fig1.pdf

# 3. Stitch multiple CSVs into a NeurIPS double-column (a)/(b) figure
figforge panel examples/training_curve.csv examples/ablation_bar.csv \
  --style neurips --labels a,b -o fig2.pdf

# 4. List built-in journal typography presets
figforge presets
```

---

## Built-in Journal Presets

| Preset | Single / Double Column | Typography | DPI | Palette | Panel Labels |
| :--- | :--- | :--- | :---: | :--- | :---: |
| `nature` | 89.0 mm / 183.0 mm | Sans-serif (7.0pt / 6.5pt ticks) | 600 | Okabe-Ito (colorblind-safe) | `a, b, c` |
| `neurips` | 68.0 mm / 139.7 mm | Sans-serif (9.0pt / 8.0pt ticks) | 600 | High-contrast ML palette | `a, b, c` |
| `ieee` | 88.9 mm / 181.9 mm | Serif (8.0pt / 7.5pt ticks) | 600 | Print & grayscale-safe | `A, B, C` |
| `acl` | 77.0 mm / 160.0 mm | Sans-serif (8.0pt / 7.5pt ticks) | 600 | High-contrast ML palette | `a, b, c` |
| `cvpr` | 82.5 mm / 174.0 mm | Sans-serif (8.5pt / 7.5pt ticks) | 600 | High-contrast ML palette | `a, b, c` |
| `cell` | 85.0 mm / 174.0 mm | Sans-serif (7.0pt / 6.5pt ticks) | 600 | Okabe-Ito (colorblind-safe) | `A, B, C` |
| `science` | 55.0 mm / 120.0 mm | Sans-serif (7.0pt / 6.0pt ticks) | 600 | Okabe-Ito (colorblind-safe) | `A, B, C` |
| `icml` | 82.5 mm / 171.0 mm | Sans-serif (8.5pt / 7.5pt ticks) | 600 | High-contrast ML palette | `a, b, c` |

---

## Reproducibility

Unlike GUI tools or chat-generated plots, every `figforge plot` run automatically writes:
- `<figure>.fig.yaml` — declarative spec (columns, style, layout, error aggregation)
- `<figure>.fig.py` — standalone Python script that reproduces the exact figure with zero lock-in

Commit both alongside your paper's code so reviewers and collaborators can regenerate every figure in one command.

---

## Roadmap & Lab Support

- [x] **v0.1**: Auto profiler (`line`/`bar`/`box`/`scatter`) + `nature` / `neurips` / `ieee` presets + `panel` stitching + compliance lint + `.fig.yaml`/`.fig.py` export
- [x] **v0.2**: Additional presets (`acl`, `cvpr`, `cell`) + `figforge batch <manifest.yaml>` multi-figure paper re-rendering
- [ ] **Pro / Lab Edition (Planned)**: Custom lab brand themes + Beamer / Reveal.js slide deck export

If `figforge` saved your camera-ready week:
- ⭐ **Star this repo** so fellow researchers find it before the next deadline.
- 💖 **GitHub Sponsors** — Vote on the next journal preset (`Cell`, `Science`, `ACL`, `CVPR`).
- 🏛️ **Lab / Workshop Consulting** — Need an automated camera-ready figure pipeline for your lab or benchmark suite? Open a GitHub Discussion to get in touch.

---

## License

[MIT](LICENSE) © 2026 figforge contributors
