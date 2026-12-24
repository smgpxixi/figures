"""多面板实验图原色。按图型分别保存，避免把含义不同的蓝色统一替换。"""

from matplotlib import rc_context

# 只在新实验图中覆盖坐标轴、网格和文字，不修改其他模板的默认设置。
def experiment_style():
    return rc_context({
        "text.color": "#000000", "axes.titlecolor": "#000000",
        "axes.labelcolor": "#222222", "axes.edgecolor": "#333333",
        "xtick.color": "#333333", "ytick.color": "#333333",
        "grid.color": "#ECECEC", "axes.linewidth": .7,
    })


PRIMARY = "#1F5EA8"
SCALING = ("#F0B27A", "#BDBDBD", "#E8A0A0", "#9FCFAC", "#C2AEDB", "#A9C4E8", PRIMARY)
SWEEP = (PRIMARY, "#4F8BCF", "#93B9E6")
STAR = "#C8414B"
MODALITIES = ("#79B8B1", "#A78BC9", "#F0B46E")
METRICS = (*MODALITIES, PRIMARY, "#A9C4E8", "#BDBDBD", "#E8A0A0")
METRIC_TEXT = ("#3F8079", "#6E519A", "#B87A2E", PRIMARY, "#3E78BE", "#555555", "#C8414B")
PAIRS = ("#2F6DB5", "#2A8C6E", "#8A63B3")
# 前两色对应基线和虚线对照。最后一条主方法始终使用 PRIMARY。
CURVES = ("#D98931", "#75869B", "#C47A7A", "#75A183", "#4F8BCF", "#93B9E6")
EVENTS = ("#E08A2E", PRIMARY, "#C95F5F", "#4E9A64", "#4F8BCF", "#93B9E6")
# 五个色系的各级亮度，按原投影图的 HLS 定义换算到 8 位 RGB。
PROJECTION_FAMILIES = (
    ("#5C2786", "#A971D6"),
    ("#274D86", "#3264AE", "#497DCA", "#7199D6"),
    ("#278659", "#2D9A66", "#32AE73", "#38C280", "#49CA8C", "#5DD099", "#71D6A5"),
    ("#864F27", "#A46130", "#C27238", "#CD8653", "#D69B71"),
    ("#665C47", "#B4A893"),
)
POINTS = ("#A971D6", "#3264AE", "#2D9A66", "#A46130", "#B4A893", "#5C2786", "#71D6A5")
POINT_TEXT = ("#62298E", "#29528E", "#298E5E", "#8E5429", "#6C614B", "#5C2786", "#298E5E")

def metric_indices(names):
    """Image、Video、Text 和 Macro 即使换列顺序也沿用原色。其他名称按出现顺序分配。"""
    keys = {"image": 0, "video": 1, "text": 2, "macro": 3}
    known = {name: keys[name.casefold()] for name in names if name.casefold() in keys}
    free = iter(i for i in range(len(METRICS)) if i not in known.values())
    return {name: known[name] if name in known else next(free) for name in names}
