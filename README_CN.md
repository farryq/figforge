<div align="center">

# 🎨 figforge

**一条命令把杂乱的实验 CSV 变成 Nature / NeurIPS / IEEE 投稿级矢量图表 —— 不写绘图代码、不手动调样式、自动导出可复现 Python 源码。**

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python >= 3.11](https://img.shields.io/badge/Python-%3E%3D3.11-3776AB?logo=python&logoColor=white)](https://python.org)

[English](README.md) · [简体中文](README_CN.md) · [30 秒上手](#30-秒极速上手) · [顶刊预设](#内置顶刊规范预设)

</div>

---

## 同一份 CSV，前后对比

| 默认 Matplotlib *(手动调样式动辄 2–3 小时)* | `figforge plot benchmark.csv --style nature` *(1 条命令，2 秒出图)* |
| :---: | :---: |
| <img src="assets/before_default_matplotlib.png" alt="默认 Matplotlib 图" width="400"/> | <img src="assets/after_figforge_nature.png" alt="figforge Nature 风格成图" width="400"/> |

### 多子图自动对齐拼接（`figforge panel`）

<p align="center">
  <img src="assets/panel_neurips.png" alt="figforge NeurIPS 多子图拼接效果" width="760"/>
</p>

---

## 核心特性

1. **自动数据画像**：读取 CSV / TSV / JSONL，自动推断 `x` / `y` / `group` / `error` 列，自动计算 `mean ± std` 或 `95% CI` 并推荐最优图型（折线、柱状、箱线、散点）。
2. **精确顶刊预设**：内置 `nature`（89mm / 183mm，7pt，Okabe-Ito 色盲友好配色）、`neurips`（68mm / 139.7mm，9pt）、`ieee`（88.9mm / 181.9mm，8pt Serif），默认 600 DPI 与 TrueType Type-42 字体嵌入。
3. **多子图一键拼接 (`panel`)**：自动对齐多个实验数据文件并标注 `a/b/c` 或 `A/B/C`。
4. **投稿合规 Lint 体检**：自动检查矢量格式、栏宽、字号下限、字体嵌入、坐标轴标签与色盲配色容量，`--strict` 可直接进 CI。
5. **100% 学术可复现**：每次出图自动附带 `<图名>.fig.yaml` 与独立可运行的 `<图名>.fig.py`，直接提交到论文代码仓。

---

## 30 秒极速上手

```bash
pip install git+https://github.com/farryq/figforge.git

# 1. 一键生成默认 Matplotlib vs Nature 风格对比 Demo
figforge demo

# 2. 单条命令出 Nature 单栏矢量 PDF + 可复现源码
figforge plot examples/training_curve.csv --style nature -o fig1.pdf

# 3. 多实验 CSV 一键拼 NeurIPS 双栏 (a)/(b) 子图
figforge panel examples/training_curve.csv examples/ablation_bar.csv \
  --style neurips --labels a,b -o fig2.pdf
```

---

## 内置顶刊规范预设

| 预设 | 单栏 / 双栏宽度 | 字体规范 | DPI | 配色方案 |
| :--- | :--- | :--- | :---: | :--- |
| `nature` | 89.0 mm / 183.0 mm | Sans-serif (7.0pt / 6.5pt) | 600 | Okabe-Ito 色盲友好 |
| `neurips` | 68.0 mm / 139.7 mm | Sans-serif (9.0pt / 8.0pt) | 600 | 高对比 ML 顶会配色 |
| `ieee` | 88.9 mm / 181.9 mm | Serif (8.0pt / 7.5pt) | 600 | 黑白打印友好高对比 |

---

## 开源协议

[MIT](LICENSE) © 2026 figforge contributors
