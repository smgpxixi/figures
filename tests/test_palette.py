"""检验图面上的数据色和透明度，避免改全局样式时覆盖专用配色。"""
import csv
from pathlib import Path
import unittest

import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.colors import to_hex

from figrecipes.trajectories import convergence, events
from figrecipes.controls import ablation, bubbles
from figrecipes.panels import schedule, projections
from figrecipes.ribbons import ribbons
from figrecipes.scaling import scaling
from figrecipes.style import paper_style


def inputs(name):
    path = Path(__file__).resolve().parents[1] / "examples" / (name + ".csv")
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def hexcolor(c):
    return to_hex(c).upper()


class PaletteTests(unittest.TestCase):
    def tearDown(self):
        plt.close("all")

    def test_lines_by_role(self):
        with paper_style():
            for fn, expected in [(convergence, ["#D98931", "#75869B", "#1F5EA8"]),
                                 (events, ["#E08A2E", "#1F5EA8", "#1F5EA8"])]:
                ax = fn(inputs(fn.__name__)).axes[0]
                self.assertEqual([hexcolor(x.get_color()) for x in ax.lines[:3]], expected)
                self.assertEqual(hexcolor(ax.lines[1].get_markerfacecolor()), "#FFFFFF")
            self.assertEqual(hexcolor(ax.patches[0].get_facecolor()), "#E9E9E9")

    def test_modality_colors_are_stable(self):
        expected = dict(Image="#79B8B1", Video="#A78BC9", Text="#F0B46E", Macro="#1F5EA8")
        for rows in [inputs("ablation"), inputs("ablation")[::-1]]:
            ax = ablation(rows).axes[0]
            self.assertEqual({b.get_label(): hexcolor(b[0].get_facecolor())
                              for b in ax.containers}, expected)
        grid = schedule(inputs("schedule")[::-1])
        legend = grid.legends[0]
        self.assertEqual({text.get_text(): hexcolor(key.get_facecolor())
                          for key, text in zip(legend.get_patches(), legend.get_texts())},
                         dict(Image="#79B8B1", Video="#A78BC9", Text="#F0B46E", Absent="#F0F0F0"))

    def test_pairs(self):
        items = bubbles(inputs("bubbles")).axes[0].collections
        self.assertEqual([hexcolor(c.get_edgecolors()[0]) for c in items[::2]],
                         ["#2F6DB5", "#2A8C6E", "#8A63B3"])
        self.assertAlmostEqual(items[0].get_facecolors()[0, 3], .14)
        self.assertAlmostEqual(items[1].get_facecolors()[0, 3], .88)

    def test_scaling_and_sweep(self):
        bars = scaling(inputs("scaling")).axes[0].patches
        self.assertEqual(list(dict.fromkeys(hexcolor(b.get_facecolor()) for b in bars)),
                         ["#F0B27A", "#BDBDBD", "#E8A0A0", "#9FCFAC", "#C2AEDB", "#A9C4E8", "#1F5EA8"])
        ax = ribbons(inputs("ribbons")).axes[0]
        self.assertEqual([hexcolor(l.get_color()) for l in ax.lines[::2]],
                         ["#1F5EA8", "#4F8BCF", "#93B9E6"])
        self.assertEqual({hexcolor(l.get_color()) for l in ax.lines[1::2]}, {"#C8414B"})
        self.assertAlmostEqual(ax.collections[0].get_alpha(), .12)

    def test_projection_layers(self):
        fig = projections(inputs("projections"))
        for ax in fig.axes:
            self.assertEqual({hexcolor(x) for x in ax.collections[0].get_facecolors()},
                             {"#A971D6", "#3264AE", "#2D9A66", "#A46130", "#B4A893", "#5C2786"})
