"""多组单因素扫描，展示均值、一个标准差的区间和实验默认点。"""
from collections import defaultdict
from math import ceil

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from matplotlib.ticker import MaxNLocator
import numpy as np

from .palette import experiment_style, STAR, SWEEP
from .style import SINGLE, WIDE


def _group(rows):
    keys = ("panel", "series", "x", "mean_pct", "sd_pct", "default")
    panels = defaultdict(lambda: defaultdict(dict))
    names = []
    for i, row in enumerate(rows, 2):
        if any(row.get(k) is None or not str(row[k]).strip() for k in keys):
            raise ValueError(f"第 {i} 行缺少字段或有空值，需要 {', '.join(keys)}")
        panel, series, x, mean, sd, default = (str(row[k]).strip() for k in keys)
        x, mean, sd = float(x), float(mean), float(sd)
        if not np.isfinite([x, mean, sd]).all() or not 0 <= mean <= 100 or sd < 0:
            raise ValueError("横坐标、均值和标准差应有限，均值范围为 0–100，标准差应非负")
        if default not in ("0", "1"):
            raise ValueError("default 应为 0 或 1")
        if series not in names:
            names.append(series)
        data = panels[panel][series]
        if x in data:
            raise ValueError(f"{panel} / {series} 的横坐标 {x} 重复")
        data[x] = mean, sd, int(default)
    if not 1 <= len(names) <= len(SWEEP):
        raise ValueError("全图需要 1 至 3 个系列，各面板共用颜色和点形")
    for panel, groups in panels.items():
        for name, data in groups.items():
            if len(data) < 2 or sum(v[2] for v in data.values()) != 1:
                raise ValueError(f"{panel} / {name} 至少需要两个观测点，且恰有一个默认点")
    return names, panels


@experiment_style()
def ribbons(rows):
    """每条线按实际 x 排序，阴影为 mean_pct ± sd_pct，星号为 default=1 的观测。

    输入列为 panel、series、x、mean_pct、sd_pct、default。面板和系列按出现顺序排列，
    横轴使用线性比例。各面板独立缩放纵轴，并保留完整 SD 范围。
    """
    names, panels = _group(rows)
    cols = min(3, len(panels))
    nrows = ceil(len(panels) / cols)
    fig, axes = plt.subplots(nrows, cols, squeeze=False, layout="constrained",
                             figsize=(SINGLE if cols == 1 else WIDE, 1.7 * nrows + .48))
    handles = {}
    for i, (panel, groups) in enumerate(panels.items()):
        ax = axes.flat[i]
        ax.set_title(panel)
        ax.grid(color="#ECECEC", lw=.6)
        ax.set_axisbelow(True)
        ax.yaxis.set_major_locator(MaxNLocator(4))
        if i % cols == 0:
            ax.set_ylabel("Score (%)")
        ticks = set()
        for name, data in groups.items():
            j = names.index(name)
            color = SWEEP[j]
            ticks.update(data)
            x = sorted(data)
            mean, sd, flags = np.asarray([data[t] for t in x]).T
            ax.fill_between(x, mean - sd, mean + sd, color=color, alpha=.12, lw=0)
            handles[name], = ax.plot(x, mean, color=color, lw=1.25, marker="os^"[j],
                                     ms=4, mec="white", mew=.45, label=name)
            k = int(flags.argmax())
            ax.plot(x[k], mean[k], "*", ms=8.5, color=STAR, mec="white", mew=.5, zorder=4)
        if len(ticks) <= 5:
            ax.set_xticks(sorted(ticks))
        else:
            ax.xaxis.set_major_locator(MaxNLocator(4))
        ax.margins(x=.10, y=.14)
    for ax in list(axes.flat)[len(panels):]:
        ax.set_axis_off()
    legend = [handles[k] for k in names]
    legend += [Patch(color=SWEEP[0], alpha=.12, lw=0, label="±1 SD"),
               Line2D([], [], marker="*", ls="none", color=STAR, ms=8, label="Default")]
    fig.legend(handles=legend, loc="outside upper center", ncols=min(3 if cols == 1 else 5, len(legend)))
    return fig
