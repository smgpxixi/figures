"""由显式参与记录和已保存的二维坐标生成多面板图。"""

from math import ceil

import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
from matplotlib.patches import Patch
import numpy as np

from .style import WIDE
from .palette import experiment_style, METRICS, POINTS, POINT_TEXT, PRIMARY as BLUE, metric_indices

GRAY, INK = "#777777", "#222222"


def _records(rows, fields):
    for index, row in enumerate(rows, 2):
        values = [row.get(key) for key in fields]
        if any(v is None or not str(v).strip() for v in values):
            raise ValueError(f"CSV row {index} requires {', '.join(fields)}")
        yield tuple(str(v).strip() for v in values)


def _categories(names):
    groups = list(dict.fromkeys(names))
    if len(groups) > len(POINTS):
        raise ValueError(f"use at most {len(POINTS)} groups")
    return groups


@experiment_style()
def schedule(rows):
    """seed,round,client,group,active 全表。显式写入 0 和 1，行末显示参与次数。"""
    records, clients, seeds, rounds = {}, {}, {}, set()
    fields = ("seed", "round", "client", "group", "active")
    for seed, step, client, group, active in _records(rows, fields):
        step = int(step)
        key = seed, step, client
        if key in records or active not in ("0", "1"):
            raise ValueError("each seed/round/client requires a single 0 or 1")
        if clients.setdefault(client, group) != group:
            raise ValueError("each client must have a consistent group")
        seeds[seed] = None
        rounds.add(step)
        records[key] = int(active)
    if not records or len(records) != len(seeds) * len(rounds) * len(clients):
        raise ValueError("provide a complete seed × round × client grid")
    rounds = sorted(rounds)
    if rounds[-1] - rounds[0] + 1 != len(rounds):
        raise ValueError("rounds must be consecutive integers")
    groups = _categories(clients.values())
    names = sorted(clients, key=lambda c: groups.index(clients[c]))
    colors = ["#F0F0F0", *(METRICS[i] for i in metric_indices(groups).values())]
    codes = np.array([groups.index(clients[c]) + 1 for c in names])
    cols = min(3, len(seeds))
    nrows = ceil(len(seeds) / cols)
    n, m = len(rounds), len(names)
    fig = plt.figure(figsize=(WIDE, .38 + nrows * (1.00 + m * .16)), layout="constrained")
    stride = max(1, ceil(n / 4))
    ticks = np.unique([0, *range(stride - 1, n, stride), n - 1])
    if len(ticks) > 2 and ticks[-1] - ticks[-2] < stride / 2:
        ticks = np.delete(ticks, -2)
    for index, seed in enumerate(seeds):
        ax = fig.add_subplot(nrows, cols, index + 1)
        mask = np.array([[records[seed, step, c] for step in rounds] for c in names])
        ax.pcolormesh(mask * codes[:, None], cmap=ListedColormap(colors),
                      vmin=0, vmax=len(groups), edgecolors="white", linewidth=.95)
        ax.set(xlim=(0, n + n * .13), ylim=(m, 0), title=f"Seed {seed}")
        ax.set_xticks(ticks + .5, labels=[str(rounds[t]) for t in ticks])
        ax.set_yticks(np.arange(m) + .5, labels=names)
        ax.tick_params(length=0, labelleft=index % cols == 0)
        ax.spines[:].set_visible(False)
        # 缺席与缺失分别处理，全零行也保留计数。
        for y, total in enumerate(mask.sum(axis=1)):
            ax.text(n * 1.065, y + .5, str(total), ha="center", va="center",
                    color=GRAY, size=7)
        ax.text(n * 1.065, -.16, "n", color=GRAY, ha="center", va="bottom", size=7)
    fig.supxlabel("Round", fontsize=8)
    keys = [Patch(fc=color, label=label)
            for color, label in zip(colors, ["Absent", *groups])]
    fig.legend(handles=keys, loc="outside upper center", ncols=min(5, len(keys)),
               handlelength=1.3, handletextpad=.4, columnspacing=1.2, frameon=False)
    return fig


def _purity(points, labels, k):
    """二维邻域中同类邻居的比例，重合点按样本顺序打破平局。"""
    # 逐点计算，避免一次性构造 N×N 距离矩阵。
    hits = 0
    for i, point in enumerate(points):
        d2 = np.square(points - point).sum(axis=1)
        d2[i] = np.inf
        nearest = np.argsort(d2, kind="stable")[:k]
        hits += np.count_nonzero(labels[nearest] == labels[i])
    return hits / (len(points) * k)


def _leaders(ax, xy, labels, colors):
    # 每类引线指向接近坐标中位数的一个实测点。分侧后按高度排序，避免标签相叠。
    sides = {-1: [], 1: []}
    for name in colors:
        cloud = xy[labels == name]
        dist = np.square(cloud - np.median(cloud, axis=0)).sum(axis=1)
        x, y = cloud[dist.argmin()]
        sides[-1 if x < 0 else 1].append((y, x, name))
    for side, anchors in sides.items():
        anchors.sort()
        slots = np.linspace(-.88, .88, len(anchors)) if len(anchors) > 1 else [0]
        for (y, x, name), height in zip(anchors, slots):
            ax.annotate(name, xy=(x, y), xytext=(1.15 * side, .6 * height + .4 * y),
                        color=colors[name], fontsize=7.4, fontweight="normal",
                        ha="left" if side > 0 else "right", va="center",
                        arrowprops=dict(arrowstyle="-", color=colors[name], lw=.7,
                                        shrinkA=2, shrinkB=3))


@experiment_style()
def projections(rows, *, k=5):
    """panel,sample,label,x,y 四组固定坐标。按出现顺序排列，第四组放大。"""
    panels, samples = {}, {}
    for panel, sample, label, x, y in _records(rows, ("panel", "sample", "label", "x", "y")):
        group = panels.setdefault(panel, {})
        if sample in group or samples.setdefault(sample, label) != label:
            raise ValueError("sample IDs must be unique per panel and keep their labels")
        point = float(x), float(y)
        if not np.isfinite(point).all():
            raise ValueError("provide finite x and y")
        group[sample] = point
    if len(panels) != 4 or any(g.keys() != samples.keys() for g in panels.values()):
        raise ValueError("four panels must share the same sample IDs")
    if (not isinstance(k, (int, np.integer)) or isinstance(k, bool)
            or not 1 <= k < len(samples)):
        raise ValueError("k must be an integer in [1, sample count)")
    labels = np.array(list(samples.values()))
    colors = dict(zip(_categories(labels), POINTS))
    inks = dict(zip(colors, POINT_TEXT))
    fig = plt.figure(figsize=(WIDE, 3.25))
    for i, (title, group) in enumerate(panels.items()):
        # 每个面板做平移和等比缩放，距离比值与近邻次序保持不变。
        xy = np.array([group[s] for s in samples])
        xy -= (xy.min(axis=0) + xy.max(axis=0)) / 2
        xy /= np.abs(xy).max() or 1
        purity = _purity(xy, labels, k)
        big = i == 3
        pos = [.355, .045, .63, .842] if big else [.17, .676 - .326 * i, .143, .298]
        ax = fig.add_axes(pos)
        width = 1.82 if big else 1.12
        ax.set(xlim=(-width, width), ylim=(-1.14, 1.14), xticks=[], yticks=[], aspect="equal")
        for spine in ax.spines.values():
            spine.set(color="#333333", linewidth=.75)
        ax.scatter(*xy.T, c=[colors[label] for label in labels],
                   s=13 if big else 3.7, alpha=1, edgecolors="white",
                   linewidths=.32 if big else .1, rasterized=len(xy) > 500)
        if big:
            ax.set_title(f"{title}    ·    {k}-NN purity  {purity:.1%}", color=BLUE,
                         fontweight="bold", pad=8)
            _leaders(ax, xy, labels, inks)
        else:
            ax.text(-.10, .56, title, transform=ax.transAxes, ha="right", va="bottom",
                    fontsize=7.5, color=INK)
            ax.text(-.10, .46, f"{purity:.1%}", transform=ax.transAxes, ha="right",
                    va="top", color=GRAY, fontsize=7.5)
    return fig
