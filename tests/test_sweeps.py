"""检查参数坐标、配对计算和投影数据，不依赖外部示例文件。"""

import unittest

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from figrecipes.sweeps import embedding, paired_sweep, sensitivity


class SweepTests(unittest.TestCase):
    def tearDown(self):
        plt.close("all")

    def test_shared_series_colors_and_actual_defaults(self):
        fig = sensitivity([
            ("Width", [4, 8, 12], {"A": [1, 3, 2], "B": [1, 2, 3]}, 8),
            ("Depth", [1, 2], {"B": [1, 3], "A": [2, 3]}, 1),
        ])
        fig.canvas.draw()
        first, second = fig.axes
        colors = [{line.get_label(): line.get_color() for line in ax.lines
                   if line.get_marker() == "o"} for ax in fig.axes]
        self.assertEqual(colors[0], colors[1])
        for ax, expected in [(first, 8), (second, 1)]:
            stars = [line for line in ax.lines if line.get_marker() == "*"]
            self.assertEqual([line.get_xdata()[0] for line in stars], [expected, expected])
        self.assertEqual(len(fig.legends), 1)

    def test_mean_of_ratios_preserves_irregular_spacing(self):
        x = [-1, .25, 1]
        fig = paired_sweep(x, [[4, 2, 2], [10, 30, 10]])
        fig.canvas.draw()
        mean = fig.axes[0].lines[-1]
        np.testing.assert_allclose(mean.get_xdata(), x)
        np.testing.assert_allclose(mean.get_ydata(), [1.5, 2, 1])

    def test_reject_wrong_shape_reference_or_order(self):
        with self.assertRaises(ValueError):
            sensitivity([("Size", [1, 2], {"A": [1]}, 1)])
        with self.assertRaises(ValueError):
            sensitivity([("Size", [1, 2], {"A": [1, 2]}, 1.5)])
        for x, samples in [([1, 1], [[3, 2]]), ([0, 1], [[3, 0]]),
                           ([1, 0], [[3, 1]]), ([0, 1], [[np.nan, 1]])]:
            with self.subTest(x=x, samples=samples), self.assertRaises(ValueError):
                paired_sweep(x, samples)

    def test_embedding_keeps_points_and_vector_legend(self):
        xy = [[1, 0], [2, 3], [4, 1]]
        fig = embedding(xy, ["A", "B", "B"])
        fig.canvas.draw()
        points = fig.axes[0].collections
        self.assertTrue(all(group.get_rasterized() for group in points))
        np.testing.assert_allclose(points[0].get_offsets(), xy[1:])
        self.assertEqual([s.get_text() for s in fig.legends[0].texts], ["A", "B"])
        with self.assertRaises(ValueError):
            embedding(xy, ["A", "B"])


if __name__ == "__main__":
    unittest.main()
