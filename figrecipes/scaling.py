"""分组柱状图。各面板共享方法顺序、颜色、纵轴和图例。"""
from decimal import Decimal, ROUND_HALF_UP

import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator
import numpy as np

from .palette import experiment_style, SCALING
from .style import WIDE


def _parse(rows):
    panels, methods = {}, {}
    for i, row in enumerate(rows, start=2):
        try:
            panel, level, method, flag = (row[key].strip() for key in
                                          ("panel", "level", "method", "focus"))
            mean = float(row["mean_pct"])
            raw = row["sd_pct"].strip()
            sd = float(raw) if raw else None
        except (AttributeError, KeyError, TypeError, ValueError) as exc:
            raise ValueError(f"第 {i} 行字段缺失或数值无效") from exc
        if not all((panel, level, method)) or flag not in ("0", "1"):
            raise ValueError(f"第 {i} 行标签为空或 focus 未填 0、1")
        if not 0 <= mean <= 100 or (sd is not None and (not np.isfinite(sd) or sd < 0)):
            raise ValueError(f"第 {i} 行 mean_pct 应在 0–100，sd_pct 应为非负有限数或留空")
        group = panels.setdefault(panel, {}).setdefault(level, {})
        if method in group:
            raise ValueError(f"记录重复 {panel} / {level} / {method}")
        if methods.setdefault(method, flag) != flag:
            raise ValueError(f"方法 {method} 的 focus 设置不一致")
        group[method] = (mean, sd)
    if not 1 <= len(panels) <= 4 or len(methods) > len(SCALING):
        raise ValueError("支持 1–4 个面板，每组最多 7 种方法")
    if list(methods.values()).count("1") != 1:
        raise ValueError("全表须有一个固定的主方法，标为 focus=1")
    for panel, levels in panels.items():
        for level, group in levels.items():
            if group.keys() != methods.keys():
                raise ValueError(f"{panel} / {level} 缺少方法，请补齐或移除整组")
    return panels, methods


@experiment_style()
def scaling(rows, *, ylabel="Score (%)"):
    """读取 panel,level,method,mean_pct,sd_pct,focus，返回 Matplotlib Figure。

    level 原样显示，百分比请在文本中写出 %。同一方法在全表使用相同的 focus。
    空白 SD 表示不画误差棒。即使均值 ± SD 超出 0–100，也完整展示该区间。
    """
    panels, methods = _parse(rows)
    base = iter(SCALING[:-1])
    colors = {m: SCALING[-1] if flag == "1" else next(base) for m, flag in methods.items()}
    points = [point for levels in panels.values() for group in levels.values()
              for point in group.values()]
    bottom = min((avg - sd for avg, sd in points if sd is not None), default=1)
    low = min(0, bottom)
    high = max(1, max(avg + (sd or 0) for avg, sd in points))
    span = high - low
    # 误差棒刚好触到零线时也要留出端帽线宽。
    ylim = (low - .04 * span if bottom <= 0 else 0, high + .15 * span)
    cols = min(2, len(panels))
    nrows = (len(panels) + cols - 1) // cols
    fig, axes = plt.subplots(nrows, cols, sharey=True, squeeze=False, layout="constrained",
                             figsize=(WIDE, 1.95 * nrows + .38))
    width = .826 / len(methods)
    for i, (title, levels) in enumerate(panels.items()):
        ax = axes.flat[i]
        centers = np.arange(len(levels))
        for j, (method, color) in enumerate(colors.items()):
            x = centers + (j - (len(methods) - 1) / 2) * width
            means, sds = zip(*(group[method] for group in levels.values()))
            ax.bar(x, means, width=width, color=color, edgecolor="white",
                   lw=.5, hatch="///", label=method, zorder=3)
            measured = [k for k, sd in enumerate(sds) if sd is not None]
            if measured:
                ax.errorbar(x[measured], [means[k] for k in measured],
                            yerr=[sds[k] for k in measured], fmt="none", capsize=1.4,
                            capthick=.6, elinewidth=.6, ecolor="#333333", zorder=4)
            if methods[method] == "1":
                for at, mean, sd in zip(x, means, sds):
                    label = Decimal(str(mean)).quantize(Decimal(".1"), rounding=ROUND_HALF_UP)
                    ax.annotate(str(label), (at, mean + (sd or 0)), xytext=(0, 2),
                                textcoords="offset points", ha="center", va="bottom",
                                color=color, fontsize=6.5, zorder=5)
        ax.set_xticks(centers, list(levels))
        ax.set(title=f"({chr(97 + i)}) {title}", ylim=ylim, xlim=(-.56, len(levels) - .44))
        ax.yaxis.set_major_locator(MaxNLocator(5))
        if i % cols == 0:
            ax.set_ylabel(ylabel)
        if bottom <= 0:
            ax.axhline(0, lw=.65, color="#333333")
        ax.grid(axis="y", ls=(0, (3, 3)), color="#B0B0B0", lw=.5, alpha=.7)
    for extra in list(axes.flat)[len(panels):]:
        extra.set_visible(False)
    handles, labels = axes.flat[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="outside upper center", ncols=len(methods),
               columnspacing=1.05, handletextpad=.35, handlelength=1.35)
    return fig
