import csv
from pathlib import Path
import tempfile
import unittest

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch
import numpy as np

from figrecipes.controls import bubbles, ablation
from figrecipes.export import export
from figrecipes.style import paper_style


EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


def sample(name):
    with (EXAMPLES / (name + ".csv")).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


class ControlsTests(unittest.TestCase):
    def tearDown(self):
        plt.close("all")

    def test_strict_export(self):
        with paper_style(), tempfile.TemporaryDirectory() as folder:
            for draw in bubbles, ablation:
                fig = draw(sample(draw.__name__))
                result = export(fig, Path(folder) / draw.__name__, entry=__file__,
                                inputs=[EXAMPLES / (draw.__name__ + ".csv")], dpi=90)
                self.assertEqual(result["outside_labels"], [])

    def test_bubble_legend_and_direction(self):
        rows = sample("bubbles")[:4]
        for row, sd in zip(rows, (0, 1, 2, 4)):
            row["sd"] = str(sd)
        fig = bubbles([rows[1], rows[0], rows[2], rows[3]])
        ax = fig.axes[0]
        self.assertEqual(sum(isinstance(p, FancyArrowPatch) for p in ax.patches), 2)
        np.testing.assert_allclose(ax.collections[0].get_offsets()[0],
                                   [float(rows[0]["x"]), float(rows[0]["y"])])
        np.testing.assert_allclose([p.get_sizes()[0] for p in ax.collections],
                                   [16, 56, 96, 176])
        np.testing.assert_allclose([key.get_markersize() ** 2 for key in
                                    fig.legends[0].get_lines()[-3:]], [16, 96, 176])

    def test_zero_sd_visible(self):
        fig = bubbles([dict(r, sd="0") for r in sample("bubbles")[:2]])
        self.assertGreater(fig.axes[0].collections[0].get_sizes()[0], 0)

    def test_invalid_pairs(self):
        a, b = sample("bubbles")[:2]
        for rows in ([], [a], [a, b, b], [a, dict(b, phase="late")],
                     [dict(a, sd="-1"), b], [dict(a, x="inf"), b],
                     [dict(a, pair=""), b], [dict(a, y=None), b]):
            with self.subTest(rows=rows), self.assertRaises(ValueError):
                bubbles(rows)

    def test_zero_baseline_and_groups(self):
        ax = ablation(sample("ablation")).axes[0]
        self.assertEqual(ax.get_ylim()[0], 0)
        np.testing.assert_allclose(ax.lines[-1].get_ydata(), [33.33, 33.33])
        self.assertEqual([t.get_text() for t in ax.texts[:2]], ["Input", "Pooling"])
        self.assertEqual(len(ax.containers), 4)
        self.assertEqual(len(ax.texts[2:]), 20)

    def test_invalid_controls(self):
        rows = sample("ablation")
        for data in ([], rows[:-1], rows + rows[:1], [dict(rows[0], value="101")],
                     [dict(rows[0], chance="20"), *rows[1:]], [dict(rows[0], chance="NaN")]):
            with self.subTest(data=data), self.assertRaises(ValueError):
                ablation(data)
