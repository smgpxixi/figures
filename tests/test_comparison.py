import unittest

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from figrecipes.comparison import grouped_bars, signed_bars, tradeoff, horizon_grid


class ComparisonTests(unittest.TestCase):
    def tearDown(self):
        plt.close("all")

    def test_bubbles_use_area_including_size_key(self):
        fig = tradeoff(["a", "b", "c"], [.5, 1, 2], [3, 4, 7], [1, 4, 16],
                       area_per_unit=2, highlight="c")
        self.assertEqual(fig.axes[0].get_xscale(), "log")
        areas = fig.axes[0].collections[0].get_sizes()
        np.testing.assert_allclose(areas, [2, 8, 32])
        np.testing.assert_allclose([obj.get_markersize()**2 for obj in fig.legends[0].get_lines()],
                                   areas)

    def test_bad_inputs(self):
        with self.assertRaises(ValueError):
            tradeoff(["x"], [0], [3], [5])
        with self.assertRaises(ValueError):
            tradeoff(["x", "y"], [.1, .3], [3, 4], [3])
        with self.assertRaises(ValueError):
            signed_bars(["x", "y"], [-.2, .4], split=2)
        with self.assertRaises(ValueError):
            grouped_bars(["x"], {"m": [1]}, highlight="other")
        with self.assertRaises(ValueError):
            horizon_grid([("set", [0, 1], [0, 1], [0, 1], [0, 1], 3)])

    def test_grouped_labels(self):
        fig = grouped_bars(["x", "y"], {"a": [.5, .6], "b": [.7, .8]}, highlight="b")
        self.assertEqual([t.get_text() for t in fig.axes[0].texts], ["0.70", "0.80"])
        self.assertEqual(fig.axes[0].get_ylim()[0], 0)

    def test_negative_and_positive(self):
        fig = signed_bars(["x", "y", "z"], [1, 0, -1], split=2)
        self.assertEqual([p.get_height() for p in fig.axes[0].patches], [1, 0, -1])
        self.assertEqual([t.get_text() for t in fig.axes[0].texts], ["+1.0", "0.0", "-1.0"])

    def test_no_interpolated_markers(self):
        ax = horizon_grid([("s", [0, 1, 2], [5, 3, 1], [0, 2], [5, 2], 1)]).axes[0]
        self.assertEqual(ax.lines[1].get_linestyle(), "None")
        np.testing.assert_array_equal(ax.lines[1].get_xdata(), [0, 2])
