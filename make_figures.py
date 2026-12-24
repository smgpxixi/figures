"""批量生成示例。所有数值和图像均为模拟输入，可用 --csv 替换气泡图数据。"""
import argparse
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from figrecipes import paper_style
from figrecipes.comparison import tradeoff, signed_bars, grouped_bars, horizon_grid
from figrecipes.sweeps import sensitivity, paired_sweep, embedding
from figrecipes.sequence import timeline, frame_grid
from figrecipes.export import export

ROOT = Path(__file__).resolve().parent
EXAMPLE = ROOT / "examples" / "tradeoff.csv"
SEED = 42


def make_tradeoff(path, highlight=None):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        table = list(csv.DictReader(stream))
    if not table:
        raise ValueError("CSV 为空")
    names = [row["name"] for row in table]
    x, y, p = ([float(row[k]) for row in table] for k in ("time_ms", "score", "size_m"))
    # 标注偏移用 pt 和模型名记录，替换数据后根据最终成图修改。
    offsets = {"Maple": (0, -11), "Larch": (0, 8)} if path.resolve() == EXAMPLE else {}
    return tradeoff(names, x, y, p, highlight=highlight or names[0], offsets=offsets)


def categories():
    return grouped_bars(["Set A", "Set B", "Set C", "Set D", "Set E", "Set F"],
                        {"Baseline": [.53, .64, .73, .51, .62, .60],
                         "Variant": [.62, .68, .67, .67, .69, .72],
                         "Proposed": [.67, .71, .79, .73, .72, .80]}, highlight="Proposed")


def change():
    return signed_bars(["North", "East", "South", "West", "Day", "Night"],
                       [2.6, -1.8, 4.2, .6, -2.9, 5.8], split=4, ylabel="Change (pp)")


def curves():
    x = np.linspace(0, 10, 81)
    sx = np.array([0, 2, 4, 6, 9])
    return horizon_grid([(name, x, .94 - (.019 + .01*i)*x - .025*np.sin(x),
                          sx, .93 - (.014 + .005*i)*sx + .01*np.cos(sx), 6)
                         for i, name in enumerate(["Group A", "Group B", "Group C", "Group D"])])


def scans():
    return sensitivity([
        ("Width", [16, 32, 64, 96],
         {"A": [.78, .81, .85, .83], "B": [.74, .72, .75, .73]}, 64),
        ("Depth", [2, 4, 6, 8],
         {"A": [.81, .85, .82, .82], "B": [.71, .75, .73, .69]}, 4),
        ("Noise", [0, .2, .4, .6],
         {"A": [.85, .84, .78, .74], "B": [.75, .74, .70, .63]}, 0)])


def paired():
    rng = np.random.default_rng(SEED)
    x = np.array([.25, .5, .75, 1., 1.5, 2.])
    raw = (1 + rng.uniform(.08, .45, (10, 1))*(x - 1)**2 +
           rng.normal(0, .04, (10, len(x)))) * rng.uniform(1, 3, (10, 1))
    return paired_sweep(x, raw, reference=1.)


def projection():
    rng = np.random.default_rng(SEED)
    xy = np.vstack([rng.normal(center, [.48, .36], (300, 2))
                    for center in [[-1, 0], [1, .7], [.45, -.77]]])
    return embedding(xy, np.repeat(["A", "B", "C"], 300), title="Synthetic coordinates")


def recording():
    rng = np.random.default_rng(SEED)
    t = np.linspace(0, 60, 301)
    y = .6 + .1*np.sin(t/3) + rng.normal(0, .055, len(t))
    y[147:162] = np.nan
    fig = timeline(t, {"Proposed": y, "Baseline": .45 + .09*np.cos(t/4)},
                   [(0, 14, "Start"), (14, 32, "Run"), (32, 46, "Pause"), (46, 60, "Run")],
                   window=9)
    fig.axes[0].set_ylabel("Score")
    return fig


def frames():
    # 几何图案由 NumPy 生成，替换时将 frame_ids 与读入的帧一并排序。
    y, x = np.mgrid[:70, :140]
    cols = []
    for j in range(5):
        col = []
        for i in range(3):
            im = np.full((70, 140, 3), [229, 238, 249], dtype=np.uint8)
            im[:, (x[0] + 10*j) % 22 == 0] = [209, 223, 242]
            im[(x-28-i*37)**2 + (y-18-j*7)**2 < 10**2] = [31, 91, 176]
            im[51:57, 12:26+25*i+j*3] = [214, 122, 39]
            col.append(im)
        cols.append(col)
    return frame_grid(cols, [[10, 12, 14]] * 5,
                      column_labels=[f"Clip {n}" for n in range(1, 6)])


PLOTS = {"tradeoff": make_tradeoff, "bars": categories, "change": change, "horizons": curves,
         "sensitivity": scans, "paired": paired, "embedding": projection, "timeline": recording,
         "frames": frames}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--only", choices=PLOTS, help="只画指定图")
    parser.add_argument("--out", type=Path, default=ROOT / "build")
    parser.add_argument("--csv", type=Path, default=EXAMPLE, help="气泡图 CSV")
    parser.add_argument("--highlight", help="气泡图重点方法，默认第一行")
    parser.add_argument("--font", help="已安装字体的名称")
    parser.add_argument("--svg", action="store_true", help="同时生成可编辑 SVG")
    args = parser.parse_args()
    with paper_style(args.font):
        for name, fn in PLOTS.items():
            if args.only and name != args.only:
                continue
            custom = name == "tradeoff" and args.csv.resolve() != EXAMPLE
            inputs = (args.csv,) if name == "tradeoff" else ()
            settings = {"recipe": name, "synthetic_example": not custom}
            if name == "tradeoff":
                settings["highlight"] = args.highlight or "first row"
            if name == "timeline":
                settings.update(window_points=9, unit="s")
            if name == "paired":
                settings["reference"] = 1.
            fig = fn(args.csv, args.highlight) if name == "tradeoff" else fn()
            try:
                export(fig, args.out / name, entry=__file__, inputs=inputs, settings=settings,
                       seed=SEED if name in ("timeline", "embedding", "paired") else None,
                       formats=("pdf", "png", "svg") if args.svg else ("pdf", "png"))
                print(f"Saved {name} in {args.out}")
            finally:
                plt.close(fig)


if __name__ == "__main__":
    main()
