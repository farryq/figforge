# figforge v0.1.0 Launch Kit

## 1. GitHub Release Notes (`v0.1.0`)

```markdown
## What's New in v0.1.0

`figforge` turns messy experiment CSV / TSV / JSONL files into Nature, NeurIPS, or IEEE-ready publication figures in one command — and automatically exports standalone reproducible Python code alongside every figure.

### Highlights
- **Automatic Data Profiling**: Infers `x`, `y`, `group`, and `error` columns, picks the right chart (`line`, `bar`, `box`, `scatter`), and computes `mean ± std` or `95% CI`.
- **Exact Journal Presets**: Built-in `nature` (89/183 mm, 7pt, Okabe-Ito colorblind-safe), `neurips` (68/139.7 mm, 9pt), and `ieee` (88.9/181.9 mm, 8pt Serif), all at 600 DPI with TrueType Type-42 font embedding.
- **Multi-Panel Stitching (`figforge panel`)**: Align multiple CSVs into publication `(a)/(b)/(c)` composite figures.
- **Camera-Ready Compliance Lint**: Validates vector output, column width, font-size minimums, Type-42 font embedding, axis labels, and colorblind palette capacity (`--strict` exits 1 on failure).
- **Zero Lock-In Reproducibility**: Every `figforge plot` writes `<name>.fig.yaml` + standalone `<name>.fig.py`.
```

---

## 2. Reddit (`r/MachineLearning` / `r/Python`)

**Title**: `[P] Camera-ready figure formatting is tedious, so I built figforge — 1 command from experiment CSV to Nature/NeurIPS PDF + reproducible .py script`

**Body**:
```markdown
Every submission week I end up spending hours wrestling with Matplotlib rcParams to hit 89mm/139.7mm column widths, 7-9pt fonts, Okabe-Ito colorblind palettes, Type-42 PDF font embedding, error bands, and aligned (a)/(b) sub-panels.

I built **figforge** (Python 3.11+, MIT, 100% local CLI):

```bash
figforge plot results.csv --style neurips -o fig1.pdf
figforge panel curve.csv ablation.csv --style nature --labels a,b -o fig2.pdf
```

The part I actually care most about for academic work: every run automatically exports a clean `.fig.yaml` spec and a standalone `.fig.py` script next to the PDF so you can commit reproducible plotting code with your paper (unlike GUI tools or chat-generated images).

Repo (with Before/After figures): https://github.com/farryq/figforge

Which journal/conference presets should I add next (`ACL`, `CVPR`, `Cell`, `Science`)?
```

---

## 3. X (Twitter) Launch Post

```text
Every camera-ready week I waste hours tweaking Matplotlib fonts, 89mm column widths, Type-42 PDF fonts, and colorblind palettes.

So I built `figforge` (open-source Python CLI):

figforge plot results.csv --style nature -o fig1.pdf

• Auto-profiles CSV/JSONL + computes mean ± std / 95% CI
• Built-in Nature / NeurIPS / IEEE presets
• Stitches (a)/(b)/(c) multi-panel figures
• Exports a standalone reproducible .fig.py script with every plot

Before vs After 👇
https://github.com/farryq/figforge
```

---

## 4. V2EX / 掘金 / 知乎 科研工具分享

**标题**：`开源了个科研绘图 CLI 工具 figforge：一条命令把实验 CSV 变成 Nature / NeurIPS 投稿级矢量图，并自动导出可复现 Python 代码`

**正文**：
```markdown
每次论文截稿前调 Matplotlib 样式都很折磨：单栏 89mm / 双栏 183mm、7pt 字体、Type-42 字体嵌入防 LaTeX 拒稿、Okabe-Ito 色盲友好配色、误差带计算、多子图 a/b/c 对齐……

写了个纯本地的 Python 开源 CLI 工具 **figforge**（MIT 协议）：
- 一条命令直接出图：`figforge plot results.csv --style nature -o fig1.pdf`
- 内置 `nature` / `neurips` / `ieee` 三套精确排版规范（600 DPI、矢量 PDF/SVG）
- `figforge panel a.csv b.csv --labels a,b` 一键拼接对齐多子图
- 自带投稿前合规 Lint 体检清单
- 每次出图同步生成 `<图名>.fig.yaml` 和独立可运行的 `<图名>.fig.py`，方便直接放进论文复现代码仓

GitHub（首页有同一份 CSV 的默认 Matplotlib vs figforge 真实对比图）：
https://github.com/farryq/figforge
```
