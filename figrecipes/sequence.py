"""时间线与按列排列的帧序列。时间按给定单位显示，窗口按采样点计数。"""
from numbers import Integral

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import Normalize
from matplotlib.patches import Patch

from .style import BLUE, GRAY, ORANGE, PALETTE, WIDE


def _increasing(values, name):
    values = np.asarray(values, dtype=float)
    if (values.ndim != 1 or not values.size or not np.isfinite(values).all()
            or np.any(np.diff(values) <= 0)):
        raise ValueError(f"{name} must be finite and strictly increasing")
    return values


def _rolling_mean(y, window):
    """边缘只除以实际可用点数。偶数窗口左侧多取一点，原缺失处保持断线。"""
    valid = np.isfinite(y)
    kernel = np.ones(window)
    total = np.convolve(np.where(valid, y, 0), kernel, mode="same")
    count = np.convolve(valid, kernel, mode="same")
    return np.divide(total, count, out=np.full_like(total, np.nan), where=valid)


def timeline(time, series, stages, *, unit="s", window=1):
    """绘制多条时间序列和可选的阶段带，返回 Figure。

    series 为 {名称: 读数序列}，首条序列以蓝色强调。NaN 表示缺测。
    stages 为按时间排序的 (开始, 结束, 名称)，允许留空或有间隙。
    输入时间与阶段边界须用同一单位。窗口按点计，采样不均时不代表固定时长。
    """
    x = _increasing(time, "time")
    if x.size < 2 or not series:
        raise ValueError("Provide two or more times and at least one series")
    if isinstance(window, bool) or not isinstance(window, Integral) or not 1 <= window <= x.size:
        raise ValueError("window must be an integer from 1 to the number of samples")
    lines = {}
    for name, values in series.items():
        y = np.asarray(values, dtype=float)
        if y.shape != x.shape or np.isinf(y).any() or not np.isfinite(y).any():
            raise ValueError(f"Invalid series {name!r}. Check length and missing values")
        lines[name] = _rolling_mean(y, window)

    intervals = list(stages)
    colors = {}
    previous = x[0]
    for start, end, label in intervals:
        if not previous <= start < end <= x[-1]:
            raise ValueError("Stages must be ordered, non-overlapping and inside the time axis")
        if label not in colors:
            colors[label] = PALETTE[len(colors) % len(PALETTE)]
        previous = end

    if intervals:
        fig, (ax, strip) = plt.subplots(
            2, 1, figsize=(WIDE, 2.5), sharex=True, height_ratios=(12, 1),
            layout="constrained",
        )
        # 共用时间轴。仅画有标注的区间，避免把空白时间误标为某个阶段。
        for start, end, label in intervals:
            strip.axvspan(start, end, color=colors[label], lw=0)
        strip.set_yticks([])
        strip.grid(False)
        fig.legend(handles=[Patch(color=c, label=k) for k, c in colors.items()],
                   loc="outside lower center", ncol=min(4, len(colors)),
                   frameon=False, handlelength=1, columnspacing=1)
    else:
        fig, ax = plt.subplots(figsize=(WIDE, 1.95), layout="constrained")
        strip = ax
    hues = [BLUE, ORANGE, GRAY] + [c for c in PALETTE if c not in (BLUE, ORANGE, GRAY)]
    for i, (name, y) in enumerate(lines.items()):
        ax.plot(x, y, label=name, color=hues[i % len(hues)], linewidth=1.7 if i == 0 else 1.1,
                zorder=3 if i == 0 else 2)
    ax.set(xlim=(x[0], x[-1]), ylabel="Value")
    ax.grid(axis="y")
    fig.legend(handles=ax.lines, loc="outside upper center",
               ncol=min(4, len(lines)), frameon=False)
    strip.set_xlabel(f"Time ({unit})")
    return fig


def frame_grid(frames, frame_ids, *, column_labels=None):
    """按 [列][行] 传入图像与源帧号，每列帧号自上而下递增。

    图像可为灰度、RGB 或 RGBA 数组。彩色图用 0–1 浮点或 0–255 整数。
    列间允许分辨率不同，保留原始比例。灰度图共用亮度范围。
    """
    ncols = len(frames)
    if not ncols or not len(frames[0]) or len(frame_ids) != ncols:
        raise ValueError("Supply nonempty frame columns and matching frame_ids")
    nrows = len(frames[0])
    if column_labels is not None and len(column_labels) != ncols:
        raise ValueError("Provide one label per column")
    images = []
    for col, (cells, ids) in enumerate(zip(frames, frame_ids)):
        if len(cells) != nrows or len(_increasing(ids, f"frame_ids[{col}]")) != nrows:
            raise ValueError("All columns need the same number of frames and matching IDs")
        for row, cell in enumerate(cells):
            image = np.asarray(cell)
            if not image.size or not (image.ndim == 2 or
                                      (image.ndim == 3 and image.shape[-1] in (3, 4))):
                raise ValueError(f"Invalid grayscale or color frame at column {col}, row {row}")
            if image.ndim == 3:
                limit = 1 if np.issubdtype(image.dtype, np.floating) else 255
                if not np.isfinite(image).all() or image.min() < 0 or image.max() > limit:
                    raise ValueError(f"Color pixels must be between 0 and {limit}")
            images.append((row, col, image))

    # 以典型宽高比确定格子尺寸，不同画幅由等比例显示自动留白。
    ratio = np.median([im.shape[0] / im.shape[1] for _, _, im in images])
    cell_width = (WIDE - .37) / ncols
    height = max(1.1, nrows * cell_width * ratio)
    head = .24 if column_labels is not None else .04
    fig, axes = plt.subplots(nrows, ncols, figsize=(WIDE, height + head + .04),
                             squeeze=False, layout="none")
    top = 1 - head / fig.get_figheight()
    bottom = .04 / fig.get_figheight()
    fig.subplots_adjust(left=.33 / WIDE, right=1 - .04 / WIDE, bottom=bottom, top=top,
                        wspace=.035, hspace=.045)
    gray = [im for _, _, im in images if im.ndim == 2]
    if gray:
        norm = Normalize(min(im.min() for im in gray), max(im.max() for im in gray))
    for row, col, image in images:
        ax = axes[row, col]
        ax.imshow(image, cmap="gray", norm=norm if image.ndim == 2 else None,
                  aspect="equal", interpolation="nearest")
        ax.set_axis_off()
    if column_labels is not None:
        for ax, label in zip(axes[0], column_labels):
            box = ax.get_position(original=True)
            fig.text(box.x0 + box.width / 2, top + .04 / fig.get_figheight(), label,
                     ha="center", va="bottom")
    axes[0, 0].annotate("", xy=(.24 / WIDE, bottom), xytext=(.24 / WIDE, top),
                        xycoords="figure fraction", arrowprops={"arrowstyle": "->", "lw": .9})
    fig.text(.10 / WIDE, (bottom + top) / 2, "Time", rotation=90, ha="center", va="center")
    return fig
