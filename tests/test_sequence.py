import unittest

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from figrecipes.sequence import frame_grid, timeline
from figrecipes.style import WIDE, paper_style


class SequenceTests(unittest.TestCase):
    def tearDown(self):
        plt.close("all")

    def test_shared_axis_and_edges(self):
        with paper_style():
            fig = timeline([0, 1, 2, 3], {"Estimate": [2, 4, 6, 8]},
                           [(0, 1, "A"), (1, 3, "B")], unit="min", window=3)
            fig.canvas.draw()
        ax, strip = fig.axes
        self.assertEqual(fig.get_figwidth(), WIDE)
        self.assertTrue(ax.get_shared_x_axes().joined(ax, strip))
        self.assertEqual(strip.get_xlabel(), "Time (min)")
        np.testing.assert_allclose(ax.lines[0].get_ydata(), [3, 4, 6, 7])

    def test_missing_values_and_no_stages(self):
        fig = timeline(range(4), {"Estimate": [0, np.nan, 12, 18]}, [], window=3)
        self.assertEqual(len(fig.axes), 1)
        np.testing.assert_allclose(fig.axes[0].lines[0].get_ydata(), [0, np.nan, 15, 15])

    def test_bad_order_or_stages(self):
        for time, stages in [
            ([0, 0, 2], []), ([0, 1, np.nan], []),
            ([0, 1, 2], [(0, 1.5, "A"), (1, 2, "B")]),
            ([0, 1, 2], [(0, 3, "A")]),
        ]:
            with self.subTest(time=time, stages=stages), self.assertRaises(ValueError):
                timeline(time, {"A": [1, 2, 3]}, stages)
        for size in [0, 4, 1.5]:
            with self.assertRaises(ValueError):
                timeline(range(3), {"A": [0, 1, 2]}, [], window=size)

    def test_frames_in_column_order(self):
        black, white = np.zeros((3, 4)), np.ones((3, 4))
        rgb = np.zeros((9, 16, 3), np.uint8)
        fig = frame_grid([[black, white], [rgb, rgb]], [[1, 2], [10, 12]],
                         column_labels=["A", "B"])
        fig.canvas.draw()
        np.testing.assert_array_equal(fig.axes[2].images[0].get_array(), white)
        self.assertEqual(fig.axes[0].images[0].get_clim(), (0, 1))
        for ax, ratio in zip(fig.axes, [4/3, 16/9, 4/3, 16/9]):
            self.assertAlmostEqual(ax.bbox.width / ax.bbox.height, ratio)

    def test_bad_frames(self):
        frames = np.zeros((1, 2, 4, 5))
        for ids in [[[2, 1]], [[3, 3]], [[1]]]:
            with self.assertRaises(ValueError):
                frame_grid(frames, ids)
        with self.assertRaises(ValueError):
            frame_grid([[np.full((3, 4, 3), 250.0)]], [[1]])


if __name__ == "__main__":
    unittest.main()
