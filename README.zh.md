# paper-viz

[English](README.md) | 中文

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

[![九张 house style 示例：分组散点与回归、带置信带的折线图、带原始点与 P 值的柱图、雨云图、分组密度曲线与均值、效应量森林图、带数值的发散色热图、直标环图、小多图与面板内趋势。Nine house-style examples: scatter, line, bar, raincloud, density, forest, heatmap, donut, small multiples](docs/house-style/hero.png)](https://xuzhen-li.github.io/paper-viz/house-style/)

<sub>新图风格示例，全库见画廊 / House-style examples for new figures; see the gallery for all figures</sub>

- [画廊 / Gallery](https://xuzhen-li.github.io/paper-viz/)
- [快速开始 / Quick start](#快速开始--quick-start)
- [House style 规范 / House style](https://xuzhen-li.github.io/paper-viz/house-style/)
- [给 agent 用 / For agents](AGENTS.md)

R 优先的科研绘图模板库。每种图是一个文件夹，含 `plot.R`、`data.csv`（模拟数据或公开数据）和 `meta.yaml`。

1. 在画廊找到图；
2. 复制文件夹，按列名换上自己的数据；
3. 运行 `Rscript plot.R`，得到矢量 PDF 和 600 dpi PNG。

agent 可以通过 catalog.json 和 llms.txt 查找模板。新图默认 house style；上图九张示例都由本仓库代码用模拟数据画成。

An R-first library of paper-figure templates. Each figure is one folder with `plot.R`, `data.csv` (simulated or open data) and `meta.yaml`.

1. Find a figure in the gallery.
2. Copy the folder and swap in your own data, keeping the column names.
3. Run `Rscript plot.R` to get a vector PDF and a 600 dpi PNG.

Agents can look up templates through catalog.json and llms.txt. New figures default to the house style; the nine examples above were drawn from simulated data by code in this repository.

## 画廊 / Gallery

- 筛选：可按任务、研究领域、数据结构、图表类型或语言筛选；一张卡片是一个主图，近重复图（`meta.yaml` 的 `variant_of`）是卡片里的切换。
- 搜索：匹配中英文标题、别名、标签、`when_to_use`、`customize` 和列名，例如「差异基因」会找到火山图和 MA 图。
- 弹窗：打开卡片看大图、用途、列说明、CSV 表头和前 5 行、脚本顶部参数和画布毫米。
- 下载：可复制 `plot.R`，或下载原始的 `plot.R`、`data.csv`、`make_data.R`。
- 深链：地址栏 `#slug` 直接打开该图，例如 <https://xuzhen-li.github.io/paper-viz/#volcano>。

<!-- English -->

- Filter: filter by task, research domain, data shape, chart family, or language in the gallery. One card is one main figure; near-duplicates (`variant_of` in `meta.yaml`) are toggles on that card.
- Search: matches titles in both languages, aliases, tags, `when_to_use`, `customize` and column names.
- Dialog: open a card for the large preview, use, column descriptions, CSV header and first 5 rows, top-of-script parameters and canvas size in mm.
- Download: copy `plot.R`, or download the raw `plot.R`, `data.csv` and `make_data.R`.
- Deep link: `#slug` opens that figure directly, for example <https://xuzhen-li.github.io/paper-viz/#volcano>.

## 分类 / Categories

<details>
<summary>分类表与缩略图 · Categories and thumbnails</summary>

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

## 快速开始 / Quick start

只要一张图：在画廊卡片里下载 `plot.R` 和 `data.csv`（另需 `styles/r/` 里的主题文件，并改 `plot.R` 顶部的 `source()` 路径）。

Need just one figure? Download `plot.R` and `data.csv` from its gallery card (you also need the theme files in `styles/r/`; fix the `source()` path at the top of `plot.R`).

复制一个图文件夹，按该目录 `meta.yaml` 的 `data_columns` 替换 `data.csv`，再出图。

Copy a figure folder, replace `data.csv` using `data_columns` in `meta.yaml`, then plot.

```bash
git clone https://github.com/Xuzhen-Li/paper-viz.git
cd paper-viz
cp -R figures/differential-expression/volcano ./volcano
cd volcano
# 按 data_columns 编辑 data.csv
Rscript plot.R
```

新图用 house style（`theme_house()` / `pv_save_house()`，见 [House style](#house-style)），旧图保留 `theme_viz()` / `pv_save()`；两者都写出 PDF、600 dpi PNG 和 1200 px 宽的 `preview.png`。`layout` 拼图同样是 R 图：一份 `plot.R` 读 `data.csv`，用 `patchwork` 等拼成多面板。

CRAN：

```r
install.packages(c(
  "MASS", "ape", "circlize", "cowplot", "ggalluvial", "ggbeeswarm", "ggplot2",
  "ggraph", "ggrepel", "ggridges", "ggseqlogo", "ggvenn", "igraph", "maps",
  "pROC", "patchwork", "scales", "scatterpie", "survival", "vegan"
))
```

Bioconductor：

```r
if (!requireNamespace("BiocManager", quietly = TRUE)) install.packages("BiocManager")
BiocManager::install(c("ComplexHeatmap", "ggplotify", "ggtree"))
```

图库里的图都用 R 出图。可选的 Python 部分需要 `matplotlib`：Python 镜像主题 `styles/python/house.py`，以及 `line-basic`、`volcano` 两个文件夹里附带的 `plot.py` 变体（变体脚本另需 `numpy`）。不要把本机绝对路径写进仓库。

## House style

新图默认用 house style（紧凑、字多、留白少）：新图用 `theme_house()` / `pv_save_house()`，旧图保留 `theme_viz()`；规范页见 <https://xuzhen-li.github.io/paper-viz/house-style/>，完整规则以 [styles/style-contract.md](styles/style-contract.md) 为准，九张参考图在 `figures/*/house-*/`。

New figures default to the house style (compact, text-dense, little white space): use `theme_house()` / `pv_save_house()` for new figures, while existing figures keep `theme_viz()`. The style page is <https://xuzhen-li.github.io/paper-viz/house-style/>; the full rules are in [styles/style-contract.md](styles/style-contract.md). The nine reference figures live in `figures/*/house-*/`.

```r
# figures/<category>/<slug>/plot.R
source("../../../styles/r/theme_house.R")   # 会顺带加载 theme_viz.R
library(ggplot2)
df <- data.frame(x = rep(1:10, 3),
                 y = c(1:10, 0.8 * (1:10) + 1, 0.5 * (1:10) + 2),
                 group = rep(c("a", "b", "c"), each = 10))   # 真实数据用 utils::read.csv("data.csv")
p <- ggplot(df, aes(x, y, colour = group)) +
  geom_line(linewidth = pv_house_lw("main")) +
  scale_colour_manual(values = unname(pv_palette("house", 3))) +
  theme_house()                               # 7/8 pt；非用图例不可时 theme_house(legend = "inside")
pv_save_house(p, "figure", cells = "2x1")    # 89 × 43 mm；只有单个 2×2 面板自动 +2 pt；会覆盖同目录的 preview.png
```

## 给 agent 用 / For agents

用法在 [AGENTS.md](AGENTS.md)。用下面的命令检索，或读 [catalog.json](catalog.json)（`tools/build_catalog.py` 生成，不要手改）。给大模型的纯文本索引是 [docs/llms.txt](docs/llms.txt)。技能说明仍见 [skills/paper-viz-gallery/SKILL.md](skills/paper-viz-gallery/SKILL.md)。

How an AI agent should use this library is in [AGENTS.md](AGENTS.md). Search with the commands below, or read [catalog.json](catalog.json) (generated by `tools/build_catalog.py`; do not edit it by hand). The plain-text index is [docs/llms.txt](docs/llms.txt). The skill note is [skills/paper-viz-gallery/SKILL.md](skills/paper-viz-gallery/SKILL.md).

```bash
python3 tools/find_figure.py volcano
python3 tools/find_figure.py 差异基因
python3 tools/find_figure.py --category population-genetics
python3 tools/find_figure.py --column pvalue
python3 tools/find_figure.py --slug volcano --json
```

## 目录 / Layout

| 路径 | 内容 |
|------|------|
| `figures/<category>/<slug>/` | `make_data.R`、`data.csv`、`plot.R`、`preview.png`、`meta.yaml` |
| `figures/schematic/<slug>/` | `template.drawio`、`figure.svg`、`preview.png`、`meta.yaml` |
| `styles/` | 主题与导出：新图用 house style（`theme_house()`），旧图保留 `theme_viz()`，见 [styles/style-contract.md](styles/style-contract.md) |
| `catalog.json` | 全库索引 |
| `AGENTS.md` | AI agent 怎么检索、换数据、出图 |
| `docs/llms.txt` | 给大模型的一行一条主图索引 |
| `docs/` | GitHub Pages 画廊（`main` 分支 `/docs`） |
| `extras/web/` | 静态嵌图与 Plotly 草稿 |
| `skills/paper-viz-gallery/` | agent 取图说明 |
| `tools/` | 目录生成与质量门 |

## 贡献 / Contributing

1. 新建 `figures/<category>/<slug>/`。`category` 只能是：`distribution`、`comparison`、`correlation`、`composition`、`heatmap`、`dimension-reduction`、`differential-expression`、`enrichment`、`population-genetics`、`genome`、`phylogeny`、`network`、`microbiome-ecology`、`clinical`、`layout`、`schematic`。
2. `make_data.R` 固定随机种子，写出小于 200KB 的 `data.csv`。`plot.R` 只读数据；新图用 house style（`theme_house()` / `pv_save_house()`，见 [House style](#house-style)），旧图保留 `theme_viz()` / `pv_save()`。`layout` 也走这一套，多面板写在同一份 `plot.R` 里。
3. `meta.yaml` 必填：`title`、`title_zh`、`slug`、`category`、`tags`（英文）、`packages`、`data_columns`、`when_to_use`、`customize`、`lang`（`R`、`Python` 或 `drawio`）。`title_zh`、`when_to_use`、`customize` 不能为空。
4. 质量门：`bash tools/check_figure.sh figures/<category>/<slug>` 必须通过，然后 `python3 tools/build_catalog.py`。

每个模板文件夹包含template.drawio和figure.svg以及preview.png，这里没有数据文件或绘图脚本。tools/build_catalog.py会拒绝任何包含嵌入图片或HTML标签的figure.svg文件。现有的draw.io模板保持原样，而新的示意图由生成SVG的Python脚本制作。

同一图型只留一版。变体写进 `plot.R` 顶部参数，并记在 `customize`。

## License

MIT. Copyright (c) 2026 Xuzhen Li. See [LICENSE](LICENSE).
