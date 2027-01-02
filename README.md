# paper-viz

English | [中文](README.zh.md)

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

[![Nine house-style examples: scatter, line, bar, raincloud, density, forest, heatmap, donut, small multiples](docs/house-style/hero.png)](https://xuzhen-li.github.io/paper-viz/house-style/)

<sub>House-style examples for new figures; see the gallery for all figures</sub>

- [Gallery](https://xuzhen-li.github.io/paper-viz/)
- [Quick start](#quick-start)
- [House style](https://xuzhen-li.github.io/paper-viz/house-style/)
- [For agents](AGENTS.md)

An R-first library of paper-figure templates. Each figure is one folder with `plot.R`, `data.csv` (simulated or open data) and `meta.yaml`.

1. Find a figure in the gallery.
2. Copy the folder and swap in your own data, keeping the column names.
3. Run `Rscript plot.R` to get a vector PDF and a 600 dpi PNG.

Agents can look up templates through catalog.json and llms.txt. New figures default to the house style; the nine examples above were drawn from simulated data by code in this repository.

## Gallery

- Filter: filter by task, research domain, data shape, chart family, or language in the gallery. One card is one main figure; near-duplicates (`variant_of` in `meta.yaml`) are toggles on that card.
- Search: matches titles in both languages, aliases, tags, `when_to_use`, `customize` and column names.
- Dialog: open a card for the large preview, use, column descriptions, CSV header and first 5 rows, top-of-script parameters and canvas size in mm.
- Download: copy `plot.R`, or download the raw `plot.R`, `data.csv` and `make_data.R`.
- Deep link: `#slug` opens that figure directly, for example <https://xuzhen-li.github.io/paper-viz/#volcano>.

## Categories

<details>
<summary>Categories and thumbnails</summary>

<!-- CATALOG:START -->

共 268 张。

| 分类 | 中文 | 数量 |
|------|------|------|
| `distribution` | 分布 | 16 |
| `comparison` | 比较 | 38 |
| `correlation` | 相关 | 21 |
| `composition` | 组成 | 18 |
| `heatmap` | 热图 | 10 |
| `dimension-reduction` | 降维 | 12 |
| `differential-expression` | 差异表达 | 6 |
| `enrichment` | 富集 | 7 |
| `population-genetics` | 群体遗传 | 20 |
| `genome` | 基因组 | 33 |
| `phylogeny` | 系统发育 | 7 |
| `network` | 网络 | 8 |
| `microbiome-ecology` | 微生物与生态 | 9 |
| `clinical` | 临床 | 9 |
| `layout` | 拼图 | 9 |
| `schematic` | 流程图 | 45 |

### 分布 `distribution`（16）

<img src="figures/distribution/beeswarm/preview.png" width="200" alt="蜂群图">
<img src="figures/distribution/density/preview.png" width="200" alt="密度图">
<img src="figures/distribution/ecdf/preview.png" width="200" alt="经验累积分布">
<img src="figures/distribution/halfeye-interval/preview.png" width="200" alt="后验分布半眼图（66% 与 95% 区间）">

### 比较 `comparison`（38）

<img src="figures/comparison/ablation-bar/preview.png" width="200" alt="消融实验柱图（house 风格）">
<img src="figures/comparison/bar-grouped/preview.png" width="200" alt="分组柱状图">
<img src="figures/comparison/bump-chart/preview.png" width="200" alt="凹凸图">
<img src="figures/comparison/calibration-before-after/preview.png" width="200" alt="温度缩放前后的可靠性图对照（含 ECE）">

### 相关 `correlation`（21）

<img src="figures/correlation/bland-altman/preview.png" width="200" alt="Bland–Altman 图">
<img src="figures/correlation/bubble/preview.png" width="200" alt="气泡图">
<img src="figures/correlation/correlation-matrix/preview.png" width="200" alt="相关矩阵">
<img src="figures/correlation/cumulative-timeline/preview.png" width="200" alt="带事件标注的累计数量时间曲线（house 风格）">
<img src="figures/correlation/house-area-scenarios/preview.png" width="200" alt="堆叠面积与情景折线、差距箭头（house 风格）">
<img src="figures/correlation/house-point-series/preview.png" width="200" alt="空心圆点时间序列与线尾标注（house 风格）">

### 组成 `composition`（18）

<img src="figures/composition/agent-eval-dashboard/preview.png" width="200" alt="智能体评测三联图：Pareto 前沿、成本分解、准确率置信区间">
<img src="figures/composition/alluvial/preview.png" width="200" alt="桑基 / 冲积图">
<img src="figures/composition/cell-proportion-stacked/preview.png" width="200" alt="带连线的细胞类型比例堆积柱">
<img src="figures/composition/donut/preview.png" width="200" alt="环形图">

### 热图 `heatmap`（10）

<img src="figures/heatmap/calendar-heatmap/preview.png" width="200" alt="按日期排列的日历热图（house 风格）">
<img src="figures/heatmap/circular-heatmap/preview.png" width="200" alt="环状热图">
<img src="figures/heatmap/cnv-heatmap/preview.png" width="200" alt="单细胞拷贝数热图（按染色体分块）">
<img src="figures/heatmap/confusion-matrix/preview.png" width="200" alt="行归一化混淆矩阵">

### 降维 `dimension-reduction`（12）

<img src="figures/dimension-reduction/lineage-pseudotime/preview.png" width="200" alt="不同谱系的拟时序表达曲线（house 风格）">
<img src="figures/dimension-reduction/nmds/preview.png" width="200" alt="非度量多维标度">
<img src="figures/dimension-reduction/opls-da/preview.png" width="200" alt="OPLS-DA 得分图">
<img src="figures/dimension-reduction/pca-biplot/preview.png" width="200" alt="PCA 得分散点">

### 差异表达 `differential-expression`（6）

<img src="figures/differential-expression/expression-trend/preview.png" width="200" alt="表达趋势图">
<img src="figures/differential-expression/ma-plot/preview.png" width="200" alt="MA 图">
<img src="figures/differential-expression/multi-group-volcano/preview.png" width="200" alt="多组差异火山图（house 风格）">
<img src="figures/differential-expression/quadrant-fc/preview.png" width="200" alt="两组对比倍数变化的四象限图">

### 富集 `enrichment`（7）

<img src="figures/enrichment/enrichment-bar/preview.png" width="200" alt="富集柱状图">
<img src="figures/enrichment/enrichment-chord/preview.png" width="200" alt="基因与富集条目的弦图（house 风格）">
<img src="figures/enrichment/enrichment-circle/preview.png" width="200" alt="多层富集圈图（house 风格）">
<img src="figures/enrichment/enrichment-dot/preview.png" width="200" alt="富集气泡图">

### 群体遗传 `population-genetics`（20）

<img src="figures/population-genetics/admixture-bar/preview.png" width="200" alt="ADMIXTURE 堆积条">
<img src="figures/population-genetics/admixture-cv/preview.png" width="200" alt="ADMIXTURE 交叉验证折线">
<img src="figures/population-genetics/allele-trajectory/preview.png" width="200" alt="古 DNA 时间序列的等位频率轨迹">
<img src="figures/population-genetics/fst-heatmap/preview.png" width="200" alt="成对 Fst 热图">

### 基因组 `genome`（33）

<img src="figures/genome/busco-bar/preview.png" width="200" alt="BUSCO 堆积条形">
<img src="figures/genome/chromosome-ideogram/preview.png" width="200" alt="染色体示意图与密度">
<img src="figures/genome/circos/preview.png" width="200" alt="基因组圈图">
<img src="figures/genome/coordinated-views/preview.png" width="200" alt="协调多视图：嵌入图、空间图与热图联动着色（house 风格）">

### 系统发育 `phylogeny`（7）

<img src="figures/phylogeny/ancestral-states/preview.png" width="200" alt="系统树上的祖先性状重建（house 风格）">
<img src="figures/phylogeny/circular-tree-trait/preview.png" width="200" alt="环形系统树加外圈性状（house 风格）">
<img src="figures/phylogeny/gene-family-cafe/preview.png" width="200" alt="物种树上的基因家族扩张/收缩（house 风格）">
<img src="figures/phylogeny/phylo-tree/preview.png" width="200" alt="分组着色系统树">

### 网络 `network`（8）

<img src="figures/network/bipartite-network/preview.png" width="200" alt="样本与物种的二分网络（house 风格）">
<img src="figures/network/chord/preview.png" width="200" alt="弦图">
<img src="figures/network/communication-network-circle/preview.png" width="200" alt="细胞通讯环形网络图">
<img src="figures/network/ligand-receptor-dot/preview.png" width="200" alt="配体-受体通讯气泡图">

### 微生物与生态 `microbiome-ecology`（9）

<img src="figures/microbiome-ecology/lefse-cladogram/preview.png" width="200" alt="差异物种分类分支图（house 风格）">
<img src="figures/microbiome-ecology/mantel-plot/preview.png" width="200" alt="Mantel 检验图">
<img src="figures/microbiome-ecology/neutral-model/preview.png" width="200" alt="群落中性模型拟合图（house 风格）">
<img src="figures/microbiome-ecology/rank-abundance/preview.png" width="200" alt="群落等级—丰度曲线（house 风格）">

### 临床 `clinical`（9）

<img src="figures/clinical/competing-risk-cif/preview.png" width="200" alt="竞争风险累积发生曲线（house 风格）">
<img src="figures/clinical/decision-curve/preview.png" width="200" alt="决策曲线分析（两个预测模型的净获益）">
<img src="figures/clinical/forest/preview.png" width="200" alt="森林图">
<img src="figures/clinical/funnel-plot/preview.png" width="200" alt="Meta 分析漏斗图（伪 95% 界与 Egger 检验）">

### 拼图 `layout`（9）

<img src="figures/layout/composite-figure/preview.png" width="200" alt="四面板拼图">
<img src="figures/layout/house-ensemble-multiples/preview.png" width="200" alt="集合成员小多图与侧边箱线（house 风格）">
<img src="figures/layout/house-mosaic-aba-kinetics/preview.png" width="200" alt="ABA 通路动态单栏拼版：时间曲线、小多图、雨云图、密度曲线（house 风格，2×4）">
<img src="figures/layout/house-mosaic-gwas/preview.png" width="200" alt="GWAS 拼版：4×1 曼哈顿图、区域图、基因型效应、等位基因频率（house 风格，4×2）">
<img src="figures/layout/house-mosaic-transcriptome/preview.png" width="200" alt="转录组总览拼版：PCA、DEG 计数、热图、GO 森林图、UpSet、环图（house 风格，4×3）">

### 流程图 `schematic`（45）

<img src="figures/schematic/action-space-agent/preview.png" width="200" alt="从文献挖掘动作空间的通用科研 agent">
<img src="figures/schematic/adna-processing/preview.png" width="200" alt="古 DNA 处理步骤">
<img src="figures/schematic/adna-swimlane/preview.png" width="200" alt="古 DNA 分工泳道">
<img src="figures/schematic/agent-brain-perception-action/preview.png" width="200" alt="大模型 agent 概念框架：感知、大脑、行动">
<!-- CATALOG:END -->

</details>

## Quick start

Need just one figure? Download `plot.R` and `data.csv` from its gallery card (you also need the theme files in `styles/r/`; fix the `source()` path at the top of `plot.R`).

Copy a figure folder, replace `data.csv` using `data_columns` in `meta.yaml`, then plot.

```bash
git clone https://github.com/Xuzhen-Li/paper-viz.git
cd paper-viz
cp -R figures/differential-expression/volcano ./volcano
cd volcano
# edit data.csv to match data_columns in meta.yaml
Rscript plot.R
```

New figures use the house style (`theme_house()` / `pv_save_house()`, see [House style](#house-style)); older figures keep `theme_viz()` / `pv_save()`. Both write a PDF, a 600 dpi PNG and a 1200 px wide `preview.png`. `layout` composites are R figures too: one `plot.R` reads `data.csv` and combines panels with `patchwork` or similar.

CRAN:

```r
install.packages(c(
  "MASS", "ape", "circlize", "cowplot", "ggalluvial", "ggbeeswarm", "ggplot2",
  "ggraph", "ggrepel", "ggridges", "ggseqlogo", "ggvenn", "igraph", "maps",
  "pROC", "patchwork", "scales", "scatterpie", "survival", "vegan"
))
```

Bioconductor:

```r
if (!requireNamespace("BiocManager", quietly = TRUE)) install.packages("BiocManager")
BiocManager::install(c("ComplexHeatmap", "ggplotify", "ggtree"))
```

All figures in the gallery are drawn with R. The optional Python parts need `matplotlib`: the Python mirror theme `styles/python/house.py`, and the `plot.py` variants included in the `line-basic` and `volcano` folders (the variant scripts also need `numpy`). Do not commit absolute local paths to the repository.

## House style

New figures default to the house style (compact, text-dense, little white space): use `theme_house()` / `pv_save_house()` for new figures, while existing figures keep `theme_viz()`. The style page is <https://xuzhen-li.github.io/paper-viz/house-style/>; the full rules are in [styles/style-contract.md](styles/style-contract.md). The nine reference figures live in `figures/*/house-*/`.

```r
# figures/<category>/<slug>/plot.R
source("../../../styles/r/theme_house.R")   # also loads theme_viz.R
library(ggplot2)
df <- data.frame(x = rep(1:10, 3),
                 y = c(1:10, 0.8 * (1:10) + 1, 0.5 * (1:10) + 2),
                 group = rep(c("a", "b", "c"), each = 10))   # for real data use utils::read.csv("data.csv")
p <- ggplot(df, aes(x, y, colour = group)) +
  geom_line(linewidth = pv_house_lw("main")) +
  scale_colour_manual(values = unname(pv_palette("house", 3))) +
  theme_house()                               # 7/8 pt; use theme_house(legend = "inside") only if a legend is unavoidable
pv_save_house(p, "figure", cells = "2x1")    # 89 x 43 mm; a single 2x2 panel gets +2 pt automatically; overwrites preview.png in the same folder
```

## For agents

How an AI agent should use this library is in [AGENTS.md](AGENTS.md). Search with the commands below, or read [catalog.json](catalog.json) (generated by `tools/build_catalog.py`; do not edit it by hand). The plain-text index is [docs/llms.txt](docs/llms.txt). The skill note is [skills/paper-viz-gallery/SKILL.md](skills/paper-viz-gallery/SKILL.md).

```bash
python3 tools/find_figure.py volcano
python3 tools/find_figure.py 差异基因
python3 tools/find_figure.py --category population-genetics
python3 tools/find_figure.py --column pvalue
python3 tools/find_figure.py --slug volcano --json
```

## Layout

| Path | Contents |
|------|------|
| `figures/<category>/<slug>/` | `make_data.R`, `data.csv`, `plot.R`, `preview.png`, `meta.yaml` |
| `figures/schematic/<slug>/` | `template.drawio`, `figure.svg`, `preview.png`, `meta.yaml` |
| `styles/` | Themes and export: new figures use the house style (`theme_house()`), older figures keep `theme_viz()`, see [styles/style-contract.md](styles/style-contract.md) |
| `catalog.json` | Index of the whole library |
| `AGENTS.md` | How an AI agent finds a figure, swaps data and plots |
| `docs/llms.txt` | One line per main figure, for language models |
| `docs/` | GitHub Pages gallery (`main` branch, `/docs`) |
| `extras/web/` | Static embeds and Plotly drafts |
| `skills/paper-viz-gallery/` | Notes on how an agent picks figures |
| `tools/` | Catalogue builder and quality checks |

## Contributing

1. Create `figures/<category>/<slug>/`. `category` must be one of: `distribution`, `comparison`, `correlation`, `composition`, `heatmap`, `dimension-reduction`, `differential-expression`, `enrichment`, `population-genetics`, `genome`, `phylogeny`, `network`, `microbiome-ecology`, `clinical`, `layout`, `schematic`.
2. `make_data.R` sets a fixed random seed and writes a `data.csv` smaller than 200KB. `plot.R` only reads data; new figures use the house style (`theme_house()` / `pv_save_house()`, see [House style](#house-style)), older figures keep `theme_viz()` / `pv_save()`. `layout` follows the same pattern, with all panels in one `plot.R`.
3. Required `meta.yaml` fields: `title`, `title_zh`, `slug`, `category`, `tags` (English), `packages`, `data_columns`, `when_to_use`, `customize`, `lang` (`R`, `Python` or `drawio`). `title_zh`, `when_to_use` and `customize` must not be empty.
4. Quality gate: `bash tools/check_figure.sh figures/<category>/<slug>` must pass, then run `python3 tools/build_catalog.py`.

Each schematic template folder contains template.drawio, figure.svg and preview.png; there is no data file or plotting script here. tools/build_catalog.py rejects any figure.svg that contains embedded images or HTML tags. Existing draw.io templates are kept as they are, and new schematics are made by Python scripts that generate SVG.

Keep only one version of each figure type. Put variants in the parameters at the top of `plot.R` and record them in `customize`.

## License

MIT. Copyright (c) 2026 Xuzhen Li. See [LICENSE](LICENSE).
