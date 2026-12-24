import csv
from pathlib import Path
import unittest

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from figrecipes.export import outside_labels
from figrecipes.palette import STAR, SWEEP
from figrecipes.ribbons import ribbons
from figrecipes.style import paper_style


class RibbonTests(unittest.TestCase):
    def setUp(self):
        path = Path(__file__).resolve().parents[1] / "examples" / "ribbons.csv"
        with path.open(encoding="utf-8", newline="") as f:
            self.rows = list(csv.DictReader(f))

    def tearDown(self):
        plt.close("all")

    def test_plotted_defaults_and_palette(self):
        with paper_style():
            fig = ribbons(self.rows)
            self.assertEqual(outside_labels(fig), [])
        self.assertEqual(len(fig.axes), 3)
        for ax in fig.axes:
            self.assertEqual([line.get_color() for line in ax.lines[::2]], list(SWEEP))
            for marker in ax.lines[1::2]:
                self.assertEqual(marker.get_color(), STAR)
                self.assertEqual(marker.get_marker(), "*")

    def test_sorting_and_full_standard_deviation(self):
        rows = self.rows[:5]
        rows[0]["sd_pct"] = "80"
        ax = ribbons(rows[::-1]).axes[0]
        np.testing.assert_allclose(ax.lines[0].get_xdata(), [0, .25, .5, .75, 1])
        # 默认值低于最高均值。星号只取决于 default 列。
        np.testing.assert_allclose(ax.lines[1].get_ydata(), [62.4])
        self.assertLess(ax.get_ylim()[0], 56.5 - 80)
        self.assertGreater(ax.get_ylim()[1], 56.5 + 80)

    def test_data_errors(self):
        rows = self.rows[:5]
        for bad in ([], rows + [rows[0]], [dict(r, default=0) for r in rows],
                    [dict(r, default=1) for r in rows],
                    [dict(rows[0], sd_pct="-1"), *rows[1:]],
                    [dict(rows[0], x="nan"), *rows[1:]],
                    [dict(rows[0], mean_pct="inf"), *rows[1:]]):
            with self.assertRaises(ValueError):
                ribbons(bad)
