"""使用配对气泡图观察变化，用分组柱状图比较消融条件。"""
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import FancyArrowPatch
from matplotlib.ticker import MaxNLocator

from matplotlib.colors import to_rgba
from .style import WIDE
from .palette import experiment_style, PAIRS, METRICS, METRIC_TEXT, metric_indices

INK, GRAY = "#222222", "#8A8A8A"


def _read(rows, names, numbers):
    if not rows:
        raise ValueError("数据表为空")
    for i, row in enumerate(rows, start=2):
        try:
            labels = tuple(row[k].strip() for k in names)
            vals = tuple(float(row[k]) for k in numbers)
        except (KeyError, TypeError, AttributeError, ValueError) as exc:
            raise ValueError(f"第 {i} 行缺少字段或数值无效") from exc
        if not all(labels) or not np.isfinite(vals).all():
            raise ValueError(f"第 {i} 行存在空标签或非有限数")
        yield labels, vals


@experiment_style()
def bubbles(rows, *, xlabel="Mean score (%)", ylabel="Peak score (%)",
            phases=("Before", "After")):
    """每个 (panel, pair) 各有一行 before 和 after，x、y 为坐标，sd 为标准差。

    同一张图使用相同的坐标范围和面积刻度。散点大小 s = 16 + 160 × sd / max(sd)
    单位为 pt²，保留最小尺寸以显示零标准差。箭头从空心点指向实心点。
    """
    panels, colors, sizes = {}, {}, []
    for (panel, pair, phase), point in _read(rows, ("panel", "pair", "phase"), ("x", "y", "sd")):
        if phase not in ("before", "after") or point[2] < 0:
            raise ValueError("phase 仅允许 before 或 after，sd 必须非负")
        values = panels.setdefault(panel, {}).setdefault(pair, {})
        if phase in values:
            raise ValueError(f"存在重复记录 {panel} / {pair} / {phase}")
        values[phase] = point
        colors.setdefault(pair, None)
        sizes.append(point[2])
    if not 1 <= len(panels) <= 6 or not 1 <= len(colors) <= len(PAIRS) or len(phases) != 2:
        raise ValueError("需要 1–6 个面板、1–7 个配对名称和两种状态标签")
    for panel, pairs in panels.items():
        for pair, values in pairs.items():
            if len(values) != 2:
                raise ValueError(f"配对不完整 {panel} / {pair}")
    colors = dict(zip(colors, PAIRS))
    scale = max(sizes) or 1.0

    def area(sd):
        return 16 + 160 * (sd / scale)

    cols = 2 if len(panels) == 4 else min(3, len(panels))
    nrows = (len(panels) + cols - 1) // cols
    fig, axes = plt.subplots(nrows, cols, squeeze=False, sharex=True, sharey=True,
                             figsize=(WIDE, 1.77 * nrows + 0.70), layout="constrained")
    for ax, (title, pairs) in zip(axes.flat, panels.items()):
        ax.set_title(title)
        ax.margins(x=.18, y=.15)
        ax.grid(color="#ECECEC")
        ax.xaxis.set_major_locator(MaxNLocator(4))
        ax.yaxis.set_major_locator(MaxNLocator(5))
        for name, points in pairs.items():
            a, b = points["before"], points["after"]
            color = colors[name]
            s1, s2 = area(a[2]), area(b[2])
            if a[:2] != b[:2]:
                ax.add_patch(FancyArrowPatch(
                    a[:2], b[:2], arrowstyle="-|>", mutation_scale=9, lw=1.1,
                    shrinkA=np.sqrt(s1)/2 + 1, shrinkB=np.sqrt(s2)/2 + 1,
                    color="#A3A3A3", connectionstyle="arc3,rad=-.2", zorder=2))
            ax.scatter(*a[:2], s=s1, edgecolor=color, facecolor=to_rgba(color, .14), lw=.9, zorder=3)
            ax.scatter(*b[:2], s=s2, edgecolor="white", facecolor=color, alpha=.88, lw=.8, zorder=4)
    for i in range(len(panels), axes.size):
        axes.flat[i].set_visible(False)
        axes.flat[i-cols].tick_params(labelbottom=True)
    fig.supxlabel(xlabel, fontsize=8)
    fig.supylabel(ylabel, fontsize=8)
    keys = [Line2D([], [], color=c, lw=2.6, label=name) for name, c in colors.items()]
    keys += [Line2D([], [], marker="o", ls="", mec="#7A7A7A" if fill == "#EFEFEF" else "white", mfc=fill, label=label)
             for fill, label in zip(("#EFEFEF", "#8F8F8F"), phases)]
    levels = np.unique(sizes)
    for sd in levels[np.unique([0, len(levels)//2, len(levels)-1])]:
        keys.append(Line2D([], [], marker="o", ms=np.sqrt(area(sd)), ls="",
                           mfc="none", mec=GRAY, label=f"SD {sd:g}"))
    fig.legend(handles=keys, loc="outside upper center", ncols=min(len(keys), 8),
               columnspacing=.95, handletextpad=.42, handlelength=2.1, borderpad=.6,
               labelspacing=1.1)
    return fig


@experiment_style()
def ablation(rows, *, ylabel="Accuracy (%)", digits=1):
    """按 group 分区。每个 variant 各有一行对应每个 metric，value 与 chance 均按百分数填。"""
    groups, metrics, levels = {}, {}, set()
    for (group, variant, metric), (value, chance) in _read(
            rows, ("group", "variant", "metric"), ("value", "chance")):
        if not 0 <= value <= 100 or not 0 <= chance <= 100:
            raise ValueError("value 和 chance 需要落在 0–100 范围")
        current = groups.setdefault(group, {}).setdefault(variant, {})
        if metric in current:
            raise ValueError(f"重复的指标 {group} / {variant} / {metric}")
        current[metric] = value
        metrics.setdefault(metric, None)
        levels.add(chance)
    if len(levels) != 1:
        raise ValueError("请为全图提供一个相同的随机水平")
    if not 1 <= len(metrics) <= len(METRICS) or digits not in (0, 1, 2):
        raise ValueError("需要 1–7 个指标，显示 0–2 位小数")
    variants = [(k, v) for rows_in_group in groups.values() for k, v in rows_in_group.items()]
    if any(v.keys() != metrics.keys() for _, v in variants):
        raise ValueError("每个变体都应包含相同的一组指标")
    chance = levels.pop()
    fig, ax = plt.subplots(figsize=(WIDE, 2.52), layout="constrained")
    # 纵排的百分数可能超过五个字符，给分区标题留出单独的一行。
    vertical = len(metrics) * len(variants) > (15 if digits == 2 else 18)
    top = 144 if vertical else 124
    x = []
    left = 0
    for i, (group, entries) in enumerate(groups.items()):
        right = left + len(entries)
        ax.axvspan(left, right, color=("#E7F0FD", "#FFFFFF")[i % 2], lw=0, zorder=0)
        if i:
            ax.axvline(left, lw=.8, color="#9A9A9A", ls=(0, (3, 2)))
        ax.text((left+right)/2, top - 8, group, color=INK, ha="center", va="center", fontsize=8)
        x.extend(np.arange(left, right) + .5)
        left = right
    width = .80 / len(metrics)
    indices = metric_indices(metrics)
    for k, name in enumerate(metrics):
        color = METRICS[indices[name]]
        centers = np.asarray(x) + (k - (len(metrics) - 1) / 2) * width
        bars = ax.bar(centers, [v[name] for _, v in variants], width, color=color, label=name,
                      edgecolor="white", lw=.5, hatch="///", zorder=2)
        ax.bar_label(bars, fmt=f"%.{digits}f", fontsize=6.8, color=METRIC_TEXT[indices[name]], padding=2,
                     rotation=90 if vertical else 0, zorder=4,
                     bbox=dict(facecolor="white", edgecolor="none", alpha=.85, pad=.3))
    line = ax.axhline(chance, lw=1, color="#6E6E6E", ls=(0, (1, 1.5)), zorder=3,
                      label=f"Chance ({chance:.1f}%)")
    ax.set(xlim=(0, left), ylim=(0, top), ylabel=ylabel, yticks=np.arange(0, 101, 20))
    ax.set_xticks(x, [k for k, _ in variants])
    ax.grid(axis="y", color="#B0B0B0", alpha=.7, ls=(0, (3, 3)))
    fig.legend(handles=[*ax.containers, line], loc="outside upper center",
               ncols=min(len(metrics) + 1, 5), columnspacing=1.6)
    return fig
