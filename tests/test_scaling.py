import csv
from pathlib import Path
import unittest

import matplotlib
matplotlib.use("Agg")
from matplotlib.colors import to_hex
from matplotlib.container import BarContainer, ErrorbarContainer
import matplotlib.pyplot as plt
import numpy as np

from figrecipes.export import outside_labels
from figrecipes.palette import SCALING
from figrecipes.scaling import scaling
from figrecipes.style import paper_style


class ScalingTests(unittest.TestCase):
    def setUp(self):
        path = Path(__file__).resolve().parents[1] / "examples" / "scaling.csv"
        with path.open(encoding="utf-8", newline="") as stream:
            self.rows = list(csv.DictReader(stream))

    def tearDown(self):
        plt.close("all")

    def test_paper_palette_and_missing_sd(self):
        with paper_style():
            fig = scaling(self.rows)
            self.assertEqual(outside_labels(fig), [])
        for ax, nerr in zip(fig.axes, [7, 0]):
            bars = [c for c in ax.containers if isinstance(c, BarContainer)]
            self.assertEqual([to_hex(c[0].get_facecolor()) for c in bars],
                             [color.lower() for color in SCALING])
            self.assertTrue(all(c[0].get_hatch() == "///" for c in bars))
            self.assertEqual(sum(isinstance(c, ErrorbarContainer) for c in ax.containers), nerr)

    def test_focus_first_and_reordered_levels(self):
        a, b = self.rows[0], self.rows[6]
        fig = scaling([b, a, dict(a, level="2"), dict(b, level="2", mean_pct="64.25")])
        bars = [c for c in fig.axes[0].containers if isinstance(c, BarContainer)]
        self.assertEqual(to_hex(bars[0][0].get_facecolor()), SCALING[-1].lower())
        self.assertEqual([t.get_text() for t in fig.legends[0].texts], [b["method"], a["method"]])
        self.assertEqual(fig.axes[0].texts[1].get_text(), "64.3")

    def test_extreme_uncertainty_unclipped(self):
        rows = [dict(self.rows[6], mean_pct="8", sd_pct="19"),
                dict(self.rows[0], mean_pct="94", sd_pct="15")]
        ax = scaling(rows).axes[0]
        low, high = ax.get_ylim()
        self.assertLess(low, -11)
        self.assertGreater(high, 109)
        np.testing.assert_allclose(ax.collections[0].get_segments()[0][:, 1], [-11, 27])

    def test_zero_endpoint_has_room_for_cap(self):
        ax = scaling([dict(self.rows[6], mean_pct="5", sd_pct="5")]).axes[0]
        self.assertLess(ax.get_ylim()[0], 0)

    def test_invalid_rows(self):
        a, b = self.rows[0], self.rows[6]
        for data in ([], [a], [b, b], [b, dict(a, focus="1")], [dict(b, sd_pct="-1")],
                     [dict(b, mean_pct="nan")], [dict(b, sd_pct="inf")], [dict(b, focus="7")],
                     [b, a, dict(a, panel="Extra")], [b, dict(b, focus="0", level="2")]):
            with self.subTest(data=data), self.assertRaises(ValueError):
                scaling(data)
