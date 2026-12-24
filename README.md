# 论文绘图手册与 Matplotlib 模板

**[浏览全部示例](docs/gallery.md)** · [绘图技巧](docs/guide.md) · [实验图的输入与图注](docs/experiments.md) · [可编辑 PPT](docs/diagrams.pptx) · [LaTeX 示例](docs/figures.tex)

这里有 17 种 Matplotlib 论文图和 2 页可编辑的机制图与方法图。9 种图可以直接读取 CSV，其余模板可以从 Python 调用。全部示例使用模拟数据，连续帧示例由几何图形生成。

| 收敛过程与逐轮增益 | 干预前后的配对气泡 |
|---|---|
| [![局部放大与增益曲线](docs/gallery/convergence.png)](examples/convergence.csv) | [![配对气泡图](docs/gallery/bubbles.png)](examples/bubbles.csv) |
| **投影与近邻纯度** | **参与日程与行计数** |
| [![固定二维投影](docs/gallery/projections.png)](examples/projections.csv) | [![按种子分开的日程矩阵](docs/gallery/schedule.png)](examples/schedule.csv) |

点击上方图片可查看对应 CSV。在 GitHub 上可直接看[图集与运行命令](docs/gallery.md)。离线使用时，下载并解压完整项目，用浏览器打开根目录的 `index.html`，即可切换预览、查看代码和统计说明。

## 快速开始

在项目根目录运行以下命令。建议使用 Python 3.10 或更新版。首次安装需要 NumPy 和 Matplotlib，绘图时无需 LaTeX。

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python make_figures.py --list
python make_figures.py --only convergence
python verify.py build/convergence.json
```

Windows PowerShell 可用 `.venv\Scripts\Activate.ps1` 激活环境。所有绘图入口都支持无图形界面运行。

```bash
python make_figures.py                 # 生成全部示例
python make_figures.py --only timeline --svg
python -m unittest discover -s tests   # 运行测试
```

每张图默认在 `build/` 写入 PDF、300 dpi PNG 和同名 JSON。指定 `--svg` 额外生成保留可编辑文字的 SVG。重新执行会更新同名文件，需要保留多个版本时用 `--out build/v2` 换目录。

## 按问题选模板

| 想表达的结果 | `--only` 参数 | 可复用函数 | 重点 |
|---|---|---|---|
| 多个基准上哪种方法更好 | [bars](docs/gallery/bars.png) | [grouped_bars](figrecipes/comparison.py) | 零基线，只标重点方法 |
| 哪些组有提升或退步 | [change](docs/gallery/change.png) | [signed_bars](figrecipes/comparison.py) | 共用零线，按正负放标注 |
| 精度、时间与规模如何权衡 | [tradeoff](docs/gallery/tradeoff.png) | [tradeoff](figrecipes/comparison.py) | 横轴取对数，面积按数值缩放 |
| 连续曲线与离散实测点有何差异 | [horizons](docs/gallery/horizons.png) | [horizon_grid](figrecipes/comparison.py) | 独立横坐标，共用图例 |
| 超参数变化是否影响结果 | [sensitivity](docs/gallery/sensitivity.png) | [sensitivity](figrecipes/sweeps.py) | 在真实默认点画星号 |
| 相对各自参照时，样本趋势是否一致 | [paired](docs/gallery/paired.png) | [paired_sweep](figrecipes/sweeps.py) | 逐样本归一，叠加均值 |
| 二维特征投影如何分布 | [embedding](docs/gallery/embedding.png) | [embedding](figrecipes/sweeps.py) | 固定坐标，只栅格化散点 |
| 一段录像中的表现何时变化 | [timeline](docs/gallery/timeline.png) | [timeline](figrecipes/sequence.py) | 阶段条共享时间轴，缺测留空 |
| 如何并排展示多段连续帧 | [frames](docs/gallery/frames.png) | [frame_grid](figrecipes/sequence.py) | 帧号升序校验，保留比例 |
| 数据规模变化时均值和误差怎样变化 | [scaling](docs/gallery/scaling.png) | [scaling](figrecipes/scaling.py) | 按组比较，完整显示误差棒 |
| 默认参数附近是否稳定 | [ribbons](docs/gallery/ribbons.png) | [ribbons](figrecipes/ribbons.py) | 同色 SD 阴影，红星标默认采样点 |
| 训练前期领先多少，后期是否追平 | [convergence](docs/gallery/convergence.png) | [convergence](figrecipes/trajectories.py) | 共享轮次，末段放大，增益用百分点 |
| 事件出现时轨迹有何变化 | [events](docs/gallery/events.png) | [events](figrecipes/trajectories.py) | 灰带按真实事件定位 |
| 哪组配置在干预后改善 | [bubbles](docs/gallery/bubbles.png) | [bubbles](figrecipes/controls.py) | 同条件配对，箭头和 SD 图例 |
| 不同类别的消融怎样分区 | [ablation](docs/gallery/ablation.png) | [ablation](figrecipes/controls.py) | 分区底色，共用机会线 |
| 表征的局部结构如何变化 | [projections](docs/gallery/projections.png) | [projections](figrecipes/panels.py) | 同一批样本，固定坐标和近邻纯度 |
| 每个客户端参与了哪几轮 | [schedule](docs/gallery/schedule.png) | [schedule](figrecipes/panels.py) | 零次参与保留空行与计数 |

| 速度与精度 | 分组变化量 | 逐案例归一 |
|---|---|---|
| ![气泡图](docs/gallery/tradeoff.png) | ![有符号柱图](docs/gallery/change.png) | ![个体与均值曲线](docs/gallery/paired.png) |

## 换成自己的数据

### 方法一　直接读 CSV

支持 `scaling`、`ribbons`、`convergence`、`events`、`bubbles`、`ablation`、`projections`、`schedule` 和 `tradeoff`。建议保留 examples 原件，把输入副本放在 private 下，使用 `--only` 明确指定模板。[八种实验图的字段、计算和图注](docs/experiments.md) 可对照着填写。

```bash
mkdir -p private
cp examples/convergence.csv private/rounds.csv
# 替换 rounds.csv 里的示例数值，保持表头和实验角色
python make_figures.py --only convergence --csv private/rounds.csv --out build/paper --svg
python verify.py build/paper/convergence.json --input-dir private
```

复制 [示例 CSV](examples/tradeoff.csv) 到 `private/results.csv`，保留列名，分别填入方法名、毫秒数、分数和以百万为单位的参数量。若改单位，同步修改轴标题或图例。数据里需要包含 `--highlight` 指定的方法名。

```bash
mkdir -p private
cp examples/tradeoff.csv private/results.csv
python make_figures.py --only tradeoff --csv private/results.csv --highlight Larch --out build/v1
python verify.py build/v1/tradeoff.json --input-dir private
```

### 方法二　在实验脚本里调用

将下面代码保存成与 `make_figures.py` 同级的 `my_plot.py`，替换标签和数值即可。所有绘图函数都返回可继续编辑的 Figure。

```python
import matplotlib.pyplot as plt
from figrecipes import paper_style
from figrecipes.comparison import signed_bars
from figrecipes.export import export

with paper_style():
    fig = signed_bars(["A", "B", "C", "D"], [-1.4, 0.8, 2.5, -0.5],
                      split=2, ylabel="Change (pp)")
    export(fig, "build/change_v1", entry=__file__,
           settings={"split": 2, "unit": "percentage points"})
    plt.close(fig)
```

示例脚本只需替换数组和标签。使用外部数据文件时，将 `inputs=["private/results.csv"]` 传给 `export`。其余模板的输入形状和示例均在 [make_figures.py](make_figures.py)。省略 `--only` 会批量生成全部图。此时 `--csv` 只用于 tradeoff。

## 固定配色

多面板实验图使用 [palette.py](figrecipes/palette.py) 中按图型保存的色值。主方法用 `#1F5EA8`。图像、视频、文本分别用 `#79B8B1`、`#A78BC9`、`#F0B46E`。换数据时保留相同的类别名称和方法顺序。9 种基础模板使用 [style.py](figrecipes/style.py) 的原有方案。详见[分图配色和输入要求](docs/experiments.md)。

## 复用机制图和方法图

[打开可编辑 PPT](docs/diagrams.pptx)。第 1 页用于上下对照两条处理路线并解释一个事件。第 2 页用于区分一次性初始化和重复执行的训练过程。文本、色块、箭头和模块均可在 PowerPoint 中修改。

| 机制对照与事件 | 一次初始化与重复更新 |
|---|---|
| ![机制对照](docs/gallery/diagram-comparison.png) | ![分阶段流程](docs/gallery/diagram-workflow.png) |

## 复用时保留哪些东西

- 一个图名对应一份入口代码、相关输入、绘图设置和同名记录。`verify.py` 对比现有文件的 SHA-256，可以找出缺失和改动。
- JSON 会记录所选入口、绘图库各模块、已声明的输入文件、环境版本、随机种子、图幅、成图哈希等。它不会备份输入或检查数据是否可信。请另行保存实验文件和对应的 Git 提交。
- 默认字体为 DejaVu Sans。可用 `--font "PingFang SC"` 或传入本机已安装的中文字体名。换字体后检查实际栏宽下是否越界。
- `private/` 与 `build/` 默认由 Git 忽略。发布前检查暂存内容及图像授权。`docs/gallery/` 仅放可分享的模拟示例。
