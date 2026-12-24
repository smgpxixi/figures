"""导出图和旁注清单，记录输入、程序、绘图参数和成图校验值。"""
from hashlib import sha256
import json
from pathlib import Path
import platform

import matplotlib as mpl
from matplotlib.text import Text
import numpy as np


def _digest(path):
    h = sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def _inputs(paths):
    files = {}
    for entry in paths:
        path = Path(entry)
        if path.name in files:
            raise ValueError(f"清单内的文件重名，请先区分文件名：{path.name}")
        files[path.name] = _digest(path)
    return files


def outside_labels(fig, tolerance_pt=0.6):
    """检查位于页面外的文字。文字互相遮挡或覆盖曲线仍需目视检查。"""
    fig.canvas.draw()
    margin = tolerance_pt * fig.dpi / 72
    page = fig.bbox.padded(margin)
    bad = []
    # 定位器会创建可视区外的预备刻度，它们在真正导出时不绘制。
    inactive = set()
    for ax in fig.axes:
        for axis in (ax.xaxis, ax.yaxis):
            bounds = sorted(axis.get_view_interval())
            for tick in axis.get_major_ticks() + axis.get_minor_ticks():
                if (not tick.get_visible() or not axis.get_visible() or not ax.axison
                        or tick.get_loc() < bounds[0] - 1e-10 or tick.get_loc() > bounds[1] + 1e-10):
                    inactive.update([tick.label1, tick.label2])
    for t in fig.findobj(Text):
        if t in inactive:
            continue
        if not t.get_visible() or not t.get_text().strip():
            continue
        box = t.get_window_extent()
        if box.width > 0 and box.height > 0 and not (
                page.contains(box.x0, box.y0) and page.contains(box.x1, box.y1)):
            bad.append(t.get_text())
    return bad


def export(fig, stem, *, entry, inputs=(), settings=None, seed=None, dpi=300,
           formats=("pdf", "png"), strict=True):
    """stem 是不带扩展名的输出路径。只记录输入文件名与哈希，不复制数据。"""
    path = Path(stem)
    if not formats or any(f not in ("pdf", "png", "svg") for f in formats):
        raise ValueError("formats 至少包含一种格式，仅接受 pdf、png、svg")
    if path.suffix:
        raise ValueError("输出路径不要带扩展名")
    source = Path(entry)
    modules = sorted(Path(__file__).parent.glob("*.py"))
    manifest = {
        "entry": source.name, "code_sha256": _inputs([source, *modules]),
        "input_sha256": _inputs(inputs), "settings": settings or {}, "seed": seed,
        "width_height_in": list(map(float, fig.get_size_inches())),
        "raster_dpi": dpi, "font_family": list(mpl.rcParams["font.family"]),
        "versions": {"python": platform.python_version(), "matplotlib": mpl.__version__,
                     "numpy": np.__version__},
    }
    json.dumps(manifest, allow_nan=False)
    outside = outside_labels(fig)
    if outside and strict:
        raise ValueError(f"请调整边距或缩短越界文字：{outside}")
    manifest["outside_labels"] = outside
    path.parent.mkdir(exist_ok=True, parents=True)
    results = {}
    with mpl.rc_context({"savefig.bbox": None}):
        for ext in formats:
            dst = path.with_suffix("." + ext)
            fig.savefig(dst, dpi=dpi)
            results[dst.name] = _digest(dst)
    manifest["output_sha256"] = results
    path.with_suffix(".json").write_text(json.dumps(manifest, ensure_ascii=False,
                                                   indent=2, allow_nan=False) + "\n",
                                         encoding="utf-8")
    return manifest
