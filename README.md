# 论文绘图手册与 Matplotlib 模板

从读者需要比较的量出发，选一张图，替换数据，导出成图和可核对的记录。这里有 **9 类可运行的图**。所有示例都用模拟数据，视频格子里的画面由几何图形生成。

[本地打开图文手册](index.html) · [阅读绘图经验与检查清单](docs/guide.md) · [查看全部示例代码](make_figures.py) · [修改全局样式](figrecipes/style.py) · [LaTeX 插图示例](docs/figures.tex)

![四个面板中连续曲线与独立采样点的对比](docs/gallery/horizons.png)

## 快速开始

在本 README 所在目录运行。建议使用 Python 3.10 或更新版。

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python make_figures.py --only tradeoff
python verify.py build/tradeoff.json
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

| 速度与精度 | 分组变化量 | 逐案例归一 |
|---|---|---|
| ![气泡图](docs/gallery/tradeoff.png) | ![有符号柱图](docs/gallery/change.png) | ![个体与均值曲线](docs/gallery/paired.png) |

## 换成自己的数据

### 方法一　直接读 CSV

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

有外部数据文件时，将 `inputs=["private/results.csv"]` 传给 `export`。其余模板的输入形状和示例均在 [make_figures.py](make_figures.py)。`--csv` 只对气泡图生效。

## 复用时保留哪些东西

- 一个图名对应一份入口代码、相关输入、绘图设置和同名记录。`verify.py` 对比现有文件的 SHA-256，可以找出缺失和改动。
- JSON 会记录所选入口、绘图库各模块、已声明的输入文件、环境版本、随机种子、图幅、成图哈希等。它不会备份输入或检查数据是否可信。请另行保存实验文件和对应的 Git 提交。
- 默认字体为 DejaVu Sans。可用 `--font "PingFang SC"` 或传入本机已安装的中文字体名。换字体后检查实际栏宽下是否越界。
- `private/` 与 `build/` 默认由 Git 忽略。发布前检查暂存内容及图像授权。`docs/gallery/` 仅放可分享的模拟示例。
