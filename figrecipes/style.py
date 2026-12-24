"""只在 with 代码块内设置论文样式，使用者可显式选择已安装的字体。"""
from contextlib import contextmanager
from matplotlib import font_manager, rc_context

SINGLE, WIDE = 3.35, 6.90  # 英寸。按稿件的实际栏宽覆盖。
BLUE, ORANGE, GRAY, RED = "#1F5BB0", "#D67A27", "#717985", "#C93346"
PALETTE = [BLUE, ORANGE, "#278675", "#8056A4", "#B74662", "#718532", "#427FA8"]
INK, GRID = "#202938", "#DDE2E9"


@contextmanager
def paper_style(font=None):
    """默认使用 Matplotlib 自带字体。中文图可显式传入本机字体名。"""
    family = font or "DejaVu Sans"
    if font:
        font_manager.findfont(font_manager.FontProperties(family=[font]),
                               fallback_to_default=False)
    with rc_context({
        "font.family": [family], "font.size": 8, "mathtext.fontset": "stix",
        "axes.labelsize": 8, "axes.titlesize": 8.5, "axes.titlepad": 5,
        "axes.linewidth": .85, "axes.edgecolor": INK, "axes.axisbelow": True,
        "text.color": INK, "axes.labelcolor": INK,
        "legend.frameon": False, "legend.fontsize": 7, "legend.handlelength": 1.8,
        "grid.color": GRID, "grid.linewidth": .55, "lines.linewidth": 1.45,
        "pdf.fonttype": 42, "svg.fonttype": "none", "hatch.linewidth": .6,
        "savefig.bbox": None, "figure.facecolor": "white", "savefig.facecolor": "white",
        **{f"{axis}tick.{key}": value for axis in "xy" for key, value in
           {"labelsize": 7.3, "color": INK, "major.width": .8,
            "major.size": 2.5, "major.pad": 2.7}.items()},
    }):
        yield
