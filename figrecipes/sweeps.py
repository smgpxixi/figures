"""参数扫描、配对实验与已计算的二维投影。函数返回可继续编辑的 Figure。"""

from collections.abc import Mapping

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import numpy as np

from .style import BLUE, GRAY, PALETTE, RED, SINGLE, WIDE


def _grid(x, reference):
    """在实际采样点上定位参照值，避免把最近的点误当成默认值。"""
    x = np.asarray(x, dtype=float)
    if x.ndim != 1 or x.size < 2 or not np.isfinite(x).all() or (np.diff(x) <= 0).any():
        raise ValueError("x must be a strictly increasing, finite vector with at least two entries")
    matches = np.flatnonzero(np.isclose(x, float(reference), rtol=1e-7, atol=1e-12))
    if matches.size != 1:
        raise ValueError("reference must match exactly one sampled x value")
    return x, matches[0]


def _colors(names):
    unique = list(dict.fromkeys(names))
    if len(unique) > len(PALETTE):
        raise ValueError(f"at most {len(PALETTE)} distinct labels fit this palette")
    return dict(zip(unique, PALETTE))


def sensitivity(panels, *, ylabel="Score"):
    """共用纵轴。每项为 (横轴名, x, {曲线名: y}, 默认 x)，建议每行放 2–4 项。"""
    data = []
    for xlabel, x, series, default in panels:
        x, index = _grid(x, default)
        if not isinstance(series, Mapping) or not series:
            raise ValueError("each panel needs a nonempty mapping from series names to values")
        values = {name: np.asarray(y, dtype=float) for name, y in series.items()}
        if any(y.shape != x.shape or not np.isfinite(y).all() for y in values.values()):
            raise ValueError("each series must contain one finite value per x")
        data.append((xlabel, x, values, index))
    if not data:
        raise ValueError("provide at least one panel")
    colors = _colors(name for _, _, series, _ in data for name in series)
    fig, axs = plt.subplots(
        1, len(data), sharey=True, squeeze=False, layout="constrained",
        figsize=(WIDE if len(data) > 1 else SINGLE, 2.1),
    )
    handles = {}
    for ax, (xlabel, x, series, index) in zip(axs[0], data):
        for name, y in series.items():
            line, = ax.plot(x, y, color=colors[name], marker="o", ms=4, lw=1.4,
                            mec="white", mew=.55, label=name)
            handles[name] = line
            ax.plot(x[index], y[index], marker="*", ms=9, color=RED, mec="white",
                    mew=.65, linestyle="none", zorder=4)
        ax.set_xlabel(xlabel)
        if len(x) <= 5:
            ax.set_xticks(x)
        ax.grid(axis="y", alpha=.65)
        ax.margins(x=.10, y=.14)
    axs[0, 0].set_ylabel(ylabel)
    star = Line2D([], [], color=RED, marker="*", ms=8, ls="none", label="Default")
    ncols = min(len(handles) + 1, 5 if len(data) > 1 else 3)
    fig.legend(handles=[*handles.values(), star], loc="outside upper center", ncols=ncols,
               frameon=False, columnspacing=1.0, handletextpad=.4)
    return fig


def paired_sweep(x, samples, *, reference=1., xlabel="Scale", ylabel="Relative error"):
    """每行是一个案例。先用该行的参照点归一化，再对案例等权求均值。"""
    x, index = _grid(x, reference)
    samples = np.asarray(samples, dtype=float)
    if samples.ndim != 2 or not len(samples) or samples.shape[1] != len(x):
        raise ValueError("samples must have shape (n_cases, len(x)), with at least one case")
    if not np.isfinite(samples).all() or (samples[:, index] == 0).any():
        raise ValueError("all observations must be finite and reference values must be nonzero")
    relative = samples / samples[:, [index]]
    mean = relative.mean(axis=0)
    if not np.isfinite(mean).all():
        raise ValueError("normalization produced non-finite values")

    fig, ax = plt.subplots(figsize=(SINGLE, 2.22), layout="constrained")
    ax.axvline(x[index], color=GRAY, linestyle=":", lw=1.1)
    individuals = ax.plot(x, relative.T, color=BLUE, alpha=.24, marker="o", ms=2.8, lw=.85)
    average, = ax.plot(x, mean, color=BLUE, marker="D", ms=5, lw=1.8,
                       mec="white", mew=.65, zorder=3)
    ax.set(xlabel=xlabel, ylabel=ylabel)
    if len(x) <= 7:
        ax.set_xticks(x)
    ax.grid(axis="y", alpha=.65)
    fig.legend([individuals[0], average], ["Individual", "Mean"], ncols=2,
               loc="outside upper center", frameon=False)
    return fig


def embedding(xy, labels, *, title=""):
    """接收固定的二维坐标，保留横纵比例。仅将密集散点栅格化。"""
    xy = np.asarray(xy, dtype=float)
    labels = np.asarray(labels)
    if xy.ndim != 2 or xy.shape[1] != 2 or not len(xy) or not np.isfinite(xy).all():
        raise ValueError("xy must contain finite 2D coordinates with shape (n, 2)")
    if labels.shape != (len(xy),):
        raise ValueError("provide exactly one label per point")
    labels = labels.astype(str)
    colors = _colors(labels)
    fig, ax = plt.subplots(figsize=(SINGLE, 2.62), layout="constrained")
    groups = {name: xy[labels == name] for name in colors}
    # 大类先画，防止小类被遮住。图例依照输入顺序排列。
    handles = {}
    for name in sorted(groups, key=lambda key: -len(groups[key])):
        handles[name] = ax.scatter(*groups[name].T, s=9, color=colors[name], alpha=.85,
                                   edgecolors="white", linewidths=.25, rasterized=True)
    ax.set(xticks=[], yticks=[], title=title)
    ax.set_aspect("equal", adjustable="datalim")
    ncols = min(3, len(colors)) if max(map(len, colors)) <= 10 else min(2, len(colors))
    fig.legend([handles[name] for name in colors], list(colors), loc="outside lower center",
               ncols=ncols, handlelength=1.2, handletextpad=.25, columnspacing=.9,
               markerscale=1.5, frameon=False)
    return fig
