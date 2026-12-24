"""在数值与图形之间保留明确的对应关系。"""
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator, FuncFormatter
from matplotlib.lines import Line2D

from .style import BLUE, ORANGE, GRAY, INK, PALETTE, SINGLE, WIDE


def _vector(values, n):
    v = np.asarray(values, dtype=float)
    if v.shape != (n,) or not n or not np.isfinite(v).all():
        raise ValueError("需要等长、非空、数值有限的一维数据")
    return v


def tradeoff(names, time, score, size, *, highlight=None, offsets=None,
             xlabel="Time (ms)", ylabel="Score", size_unit="M", area_per_unit=None):
    """圆面积与 size 严格成比例。偏移字典的数值为 (水平, 垂直) 印刷点。"""
    names = list(names)
    n = len(names)
    x, y, z = (_vector(v, n) for v in (time, score, size))
    if len(set(names)) != n or (highlight is not None and highlight not in names):
        raise ValueError("名称需要唯一，高亮项必须在名称列表中")
    if (x <= 0).any() or (z <= 0).any():
        raise ValueError("对数轴耗时和气泡面积必须为正")
    scale = 250 / z.max() if area_per_unit is None else float(area_per_unit)
    if not np.isfinite(scale) or scale <= 0:
        raise ValueError("面积系数必须是正数")
    fig, ax = plt.subplots(figsize=(SINGLE, 2.38), layout="constrained")
    ax.set(xscale="log", xlabel=xlabel, ylabel=ylabel)
    ax.grid()
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}"))
    ax.margins(x=.25, y=.31)
    colors = [BLUE if k == highlight else "#9DABB9" for k in names]
    ax.scatter(x, y, s=z * scale, c=colors, linewidths=0, zorder=3)
    for name, xi, yi, color in zip(names, x, y, colors):
        dx, dy = (offsets or {}).get(name, (0, 11))
        ax.annotate(name, (xi, yi), xytext=(dx, dy), textcoords="offset points",
                    ha="left" if dx > 0 else "right" if dx < 0 else "center",
                    va="bottom" if dy > 0 else "top" if dy < 0 else "center",
                    color=BLUE if color == BLUE else INK, fontsize=7.2)
    # 面积图例用同一个比例尺，避免 padding 常数把图注里的“正比”变成近似。
    sizes = np.unique(z)
    samples = sizes[np.unique([0, len(sizes) // 2, len(sizes) - 1])]
    handles = [Line2D([], [], marker="o", ls="", color=GRAY, markeredgewidth=0,
                      markersize=np.sqrt(v * scale), label=f"{v:g}{size_unit}") for v in samples]
    fig.legend(handles=handles, loc="outside lower center", ncols=len(handles),
               handlelength=2.5, borderpad=.75, columnspacing=1.2)
    return fig


def signed_bars(labels, values, *, split=None, ylabel="Change", digits=1):
    """共享零线，在两组之间插入空位。split 是第二组起始下标。"""
    n = len(labels)
    y = _vector(values, n)
    x = np.arange(n, dtype=float)
    if split is not None:
        if not isinstance(split, int) or not 0 < split < n:
            raise ValueError("split 需要落在两个分组之间")
        x[split:] += .65
    fig, ax = plt.subplots(figsize=(SINGLE if n <= 8 else WIDE, 2.1), layout="constrained")
    ax.set_ylabel(ylabel)
    ax.grid(axis="y", ls=(0, (4, 2)))
    if split is not None:
        ax.axvline((x[split - 1] + x[split]) / 2, lw=.75, ls="--", color=GRAY)
    ax.bar(x, y, color=np.where(y < 0, "#B4BFCB", BLUE), width=.68,
           hatch="//", edgecolor="white", lw=.6)
    ax.axhline(0, color=INK, lw=.95)
    span = (max(0, y.max()) - min(0, y.min())) or 1
    ax.set_ylim(min(y.min(), 0) - .18 * span, max(y.max(), 0) + .18 * span)
    ax.set_xticks(x, labels, rotation=28, ha="right", rotation_mode="anchor")
    ax.yaxis.set_major_locator(MaxNLocator(5))
    for xi, yi in zip(x, y):
        label = f"{yi:+.{digits}f}" if yi else f"{yi:.{digits}f}"
        ax.annotate(label, (xi, yi), xytext=(0, 2 if yi >= 0 else -2),
                    textcoords="offset points", ha="center",
                    va="bottom" if yi >= 0 else "top", fontsize=6.8,
                    color=BLUE if yi >= 0 else INK)
    return fig


def grouped_bars(labels, series, *, highlight, ylabel="Score"):
    """所有柱子从零起，只标重点系列。series 为 {方法名: 多组值}。"""
    if highlight not in series or not 1 <= len(series) <= len(PALETTE):
        raise ValueError("请指定存在的高亮方法，最多七种方法")
    vectors = [_vector(v, len(labels)) for v in series.values()]
    fig, ax = plt.subplots(figsize=(WIDE, 2.2), layout="constrained")
    x = np.arange(len(labels))
    width = .82 / len(series)
    others = iter([GRAY, ORANGE] + PALETTE[2:])
    for i, (k, values) in enumerate(zip(series, vectors)):
        color = BLUE if k == highlight else next(others)
        bars = ax.bar(x + (i - (len(series) - 1) / 2) * width, values, width=width,
                      label=k, color=color, edgecolor="white", linewidth=.6,
                      hatch="//" if k == highlight else "")
        if k == highlight:
            ax.bar_label(bars, fmt="%.2f", padding=2, color=color, fontsize=7)
    ax.margins(y=.17)
    ax.set_xticks(x, labels)
    ax.set_ylabel(ylabel)
    ax.grid(axis="y")
    ax.axhline(0, color=INK, linewidth=.8)
    fig.legend(loc="outside upper center", ncols=min(len(series), 4))
    return fig


def horizon_grid(panels, *, xlabel="Horizon (s)", ylabel="Score", share_y=True):
    """每个面板为 (标题, 连续 x, 连续 y, 采样 x, 采样 y, 标记位置)。
    连续线与离散点使用各自的 x 数组。各面板共享一份图例。
    """
    if not 1 <= len(panels) <= 8:
        raise ValueError("请输入 1 至 8 个面板")
    prepared = []
    for title, x, y, sx, sy, at in panels:
        x, sx = _vector(x, len(x)), _vector(sx, len(sx))
        if not np.isfinite(at) or np.any(np.diff(x) <= 0) or np.any(np.diff(sx) <= 0):
            raise ValueError("时间需要严格递增，参考线位置应是有限数")
        if at < min(x[0], sx[0]) or at > max(x[-1], sx[-1]):
            raise ValueError("参考线应在可视时距内")
        prepared.append((title, x, _vector(y, len(x)), sx, _vector(sy, len(sx)), at))
    cols = min(4, len(panels))
    rows = (len(panels) + cols - 1) // cols
    fig, axes = plt.subplots(rows, cols, squeeze=False, sharey=share_y,
                             figsize=(WIDE, 1.5 * rows + .65), layout="constrained")
    for ax, (title, x, y, sx, sy, at) in zip(axes.flat, prepared):
        ax.plot(x, y, color=GRAY, label="Continuous")
        ax.plot(sx, sy, ls="none", marker="o", color=BLUE, ms=5,
                mec="white", mew=.6, label="Sampled", zorder=4)
        ax.axvline(at, color=ORANGE, ls="--", lw=1, label="Reference")
        ax.set_title(title)
        ax.grid()
        ax.xaxis.set_major_locator(MaxNLocator(4))
        ax.yaxis.set_major_locator(MaxNLocator(4))
    for ax in list(axes.flat)[len(prepared):]:
        ax.set_axis_off()
    handles, names = axes[0, 0].get_legend_handles_labels()
    fig.legend(handles, names, loc="outside upper center", ncols=3)
    fig.supxlabel(xlabel, fontsize=8)
    fig.supylabel(ylabel, fontsize=8)
    return fig
