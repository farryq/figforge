# Changelog

## [0.2.0] - 2026-11-28

### Added
- Three new publication presets: `acl` (ACL/EMNLP), `cvpr` (CVPR/ICCV/ECCV), and `cell` (Cell Press).
- `figforge batch <manifest.yaml>` command to re-render all figures in a LaTeX paper from one declarative manifest.

## [0.1.0] - 2026-11-28

### Added
- Automatic CSV/TSV/JSONL profiling (`line`, `bar`, `box`, `scatter`) with `mean ± std` and `95% CI` aggregation.
- Built-in `nature`, `neurips`, and `ieee` presets at 600 DPI with Type-42 font embedding.
- Multi-panel `(a)/(b)/(c)` stitching (`figforge panel`), compliance linter, and standalone `.fig.yaml` + `.fig.py` reproducibility export.
