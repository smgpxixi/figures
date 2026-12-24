"""实测轨迹模板。输入为 csv.DictReader 产生的长表，每行记录一种方法的一次观测。"""
from collections import defaultdict
from math import ceil

import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from matplotlib.ticker import MaxNLocator
import numpy as np

from .style import SINGLE, WIDE
from .palette import experiment_style, CURVES, EVENTS, PRIMARY as BLUE


def _panels(rows, *, separate_seeds):
    # 将角色与方法显式绑定，调整 CSV 的行顺序不会颠倒差值方向。
    roles, scores, flags = {}, defaultdict(dict), {}
    keys = ("condition", "seed", "round", "method", "role", "score_pct")
    if separate_seeds:
        keys += ("event",)
    for i, row in enumerate(rows, 2):
        if any(row.get(k) is None or not str(row[k]).strip() for k in keys):
            raise ValueError(f"第 {i} 行缺少字段或有空值，需要 {', '.join(keys)}")
        condition, seed, time, method, role, score = (str(row[k]).strip() for k in keys[:6])
        t, y = int(time), float(score)
        if t < 0 or not 0 <= y <= 100:
            raise ValueError("轮号应为非负整数，score_pct 需要在 0 到 100 之间")
        if role not in ("baseline", "focus", "other") or roles.setdefault(method, role) != role:
            raise ValueError("方法角色必须固定为 baseline、focus 或 other")
        key = (condition, seed, t)
        if method in scores[key]:
            raise ValueError(f"{key} 中的 {method} 重复")
        scores[key][method] = y
        if separate_seeds:
            flag = str(row["event"]).strip()
            if flag not in ("0", "1") or flags.setdefault(key, flag) != flag:
                raise ValueError(f"{key} 的各方法须共用相同的事件标记 0 或 1")

    by_role = {role: sorted(m for m in roles if roles[m] == role)
               for role in ("baseline", "focus", "other")}
    if len(by_role["baseline"]) != 1 or len(by_role["focus"]) != 1 or len(roles) > 1 + len(CURVES):
        raise ValueError("需要一个 baseline、一个 focus，可加 other，合计最多七种方法")
    methods = by_role["baseline"] + by_role["other"] + by_role["focus"]
    groups = defaultdict(lambda: defaultdict(dict))
    for (condition, seed, t), values in scores.items():
        if values.keys() != roles.keys():
            raise ValueError(f"{condition} / {seed} / {t} 的方法不完整")
        panel = (condition, seed if separate_seeds else None)
        groups[panel][t][seed] = [values[m] for m in methods]

    panels = []
    for (condition, seed), rounds in groups.items():
        x = np.array(sorted(rounds))
        if len(x) < 2 or any(values.keys() != rounds[x[0]].keys() for values in rounds.values()):
            raise ValueError("每个面板至少两轮，每轮必须覆盖同一批种子")
        y = np.array([np.mean(list(rounds[t].values()), axis=0) for t in x]).T
        band = [t for t in x if separate_seeds and flags[condition, seed, t] == "1"]
        title = f"{condition} · Seed {seed}" if separate_seeds else condition
        panels.append((title, x, y, band))
    return methods, panels


def _lines(ax, methods, x, y, *, detail=False, event=False):
    handles = []
    for i, (name, values) in enumerate(zip(methods, y)):
        focus = i == len(methods) - 1
        color = BLUE if focus else (EVENTS if event else CURVES)[i]
        marker = "o" if focus else "so^Dvp"[i]
        hollow = i == 1 and not focus
        line, = ax.plot(x, values, label=name, color=color,
                        lw=(1.85 if focus else 1.25) * (.72 if detail else 1),
                        ls=(0, (3, 1.6)) if hollow else "-", marker=marker,
                        ms=2.9 if detail else 4.1, mew=.8 if hollow else .55,
                        mec=color if hollow else "white", mfc="white" if hollow else color,
                        alpha=.8 if not event and not focus and i in (2,3) else 1,
                        markevery=max(1, len(x) // 25))
        handles.append(line)
    ax.grid(axis="y", color="#DDE4EC" if detail else "#ECECEC")
    return handles


def _ticks(ax, x):
    # 刻度从实测轮号选取，稀疏采样时保留横向间隔。
    idx = np.linspace(0, len(x) - 1, min(8, len(x)), dtype=int)
    ax.set_xticks(x[idx])
    ax.set_xlim(x[0] - .45, x[-1] + .45)


def _zoom(ax, methods, x, y):
    """放大最后三个实测点。为放大框预留空白，避免遮挡轨迹。"""
    if len(x) < 4:
        return
    # 选择右侧轨迹距上边或下边更远的区域。边界处把前一轮也纳入检查。
    start = max(0, np.searchsorted(x, x[0] + .38 * np.ptp(x)) - 1)
    right = y[:, start:]
    low, high = y.min(), y.max()
    gap = max(1, high - low)
    above = high - right.max() > right.min() - low
    if above:
        high = max(high, 2 * right.max() - low)
    else:
        low = min(low, 2 * right.min() - high)
    ax.set_ylim(low - .09 * gap, high + .09 * gap)
    box = ax.inset_axes([.54, .59 if above else .15, .415, .30], facecolor="#F5F8FC")
    box.set_in_layout(False)
    _lines(box, methods, x[-3:], y[:, -3:], detail=True)
    box.set_xticks(x[-3:])
    box.margins(x=.12, y=.20)
    box.tick_params(labelsize=6, pad=1, length=1.6)
    box.yaxis.set_major_locator(MaxNLocator(2))
    box.ticklabel_format(axis="y", useOffset=False)
    for spine in box.spines.values():
        spine.set_color("#61758D")
    ax.indicate_inset_zoom(box, edgecolor="#7F90A4", alpha=.8, lw=.65)


@experiment_style()
def convergence(rows):
    """按条件画各轮种子均值和 focus 减 baseline 的百分点差。满四轮时放大末三轮。

    输入列为 condition、seed、round、method、role、score_pct。
    每个条件内应有完整的种子 × 轮次 × 方法记录。条件间的轮次可不同。
    """
    methods, panels = _panels(rows, separate_seeds=False)
    cols, nrows = min(2, len(panels)), ceil(len(panels) / 2)
    fig, axes = plt.subplots(nrows * 2, cols, squeeze=False, layout="constrained",
                             height_ratios=[3, 1] * nrows,
                             figsize=(SINGLE if cols == 1 else WIDE, 2.65 * nrows + .35))
    for i in range(nrows * cols):
        r, col = divmod(i, cols)
        top, bottom = axes[2*r:2*r+2, col]
        if i >= len(panels):
            top.set_axis_off()
            bottom.set_axis_off()
            continue
        title, x, y, _ = panels[i]
        bottom.sharex(top)
        handles = _lines(top, methods, x, y)
        top.fill_between(x, y[0], y[-1], color=BLUE, alpha=.09, lw=0)
        top.set_title(title)
        top.yaxis.set_major_locator(MaxNLocator(4))
        top.tick_params(axis="x", labelbottom=False)
        _ticks(bottom, x)
        _zoom(top, methods, x, y)
        delta = y[-1] - y[0]
        bottom.axhline(0, color="#B9BEC5", lw=.7)
        bottom.fill_between(x, 0, delta, color=BLUE, alpha=.18)
        bottom.plot(x, delta, color=BLUE, lw=1.25)
        bottom.grid(axis="y", color="#ECECEC")
        bottom.yaxis.set_major_locator(MaxNLocator(2))
        bottom.margins(y=.15)
        bottom.set_xlabel("Round")
        if col == 0:
            top.set_ylabel("Score (%)")
            bottom.set_ylabel("Δ (pp)")
    fig.legend(handles=handles, loc="outside upper center", ncols=min(3 if cols == 1 else 4, len(methods)),
               title=f"Δ = {methods[-1]} − {methods[0]}", title_fontsize=7)
    return fig


@experiment_style()
def events(rows, *, chance_pct=None):
    """每个条件和种子各画一格。event 为 0 或 1，值为 1 时标记该轮。

    其他列与 convergence 一致。chance_pct 可传 0 到 100 的随机水平。
    """
    methods, panels = _panels(rows, separate_seeds=True)
    if chance_pct is not None and not 0 <= chance_pct <= 100:
        raise ValueError("chance_pct 需要在 0 到 100 之间")
    cols, nrows = min(2, len(panels)), ceil(len(panels) / 2)
    fig, axes = plt.subplots(nrows, cols, squeeze=False, layout="constrained", sharey=True,
                             figsize=(SINGLE if cols == 1 else WIDE, 1.95 * nrows + .38))
    shade = "#E9E9E9"
    for i, ax in enumerate(axes.flat):
        if i >= len(panels):
            ax.set_axis_off()
            continue
        title, x, y, band = panels[i]
        for t in band:
            ax.axvspan(t - .42, t + .42, lw=0, color=shade, zorder=0)
        handles = _lines(ax, methods, x, y, event=True)
        handles.append(Patch(facecolor=shade, label="Event"))
        if chance_pct is not None:
            handles.append(ax.axhline(chance_pct, ls=":", lw=1, color="#9A9A9A", label="Chance"))
        _ticks(ax, x)
        ax.margins(y=.13)
        ax.set(title=title, xlabel="Round")
        ax.yaxis.set_major_locator(MaxNLocator(5))
        if i % cols == 0:
            ax.set_ylabel("Score (%)")
    fig.legend(handles=handles, loc="outside upper center",
               ncols=min(3 if cols == 1 else 5, len(handles)))
    return fig
