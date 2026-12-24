"""核验事件计数、样本匹配和近邻比例，以及示例的版心边界。"""

import csv
from pathlib import Path
import unittest

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from figrecipes.export import outside_labels
from figrecipes.panels import _purity, projections, schedule
from figrecipes.style import paper_style


def records():
    return [dict(panel=p, sample=i, label="AB"[i // 2], x=x, y=0)
            for p in ("P1", "P2", "P3", "P4") for i, x in enumerate((0, 1, 8, 9))]


def grid():
    return [dict(seed=s, client=c, group="Red", round=r, active=int(s == r and c == "A"))
            for s in (1, 2) for c in ("A", "B") for r in (2, 1)]


class PanelTests(unittest.TestCase):
    def tearDown(self):
        plt.close("all")

    def test_schedule_counts_empty_client_and_sorts_rounds(self):
        fig = schedule(grid())
        for i, ax in enumerate(fig.axes):
            self.assertEqual([t.get_text() for t in ax.texts], ["1", "0", "n"])
            np.testing.assert_array_equal(ax.collections[0].get_array().reshape(2, 2),
                                          [[1 - i, i], [0, 0]])

    def test_schedule_rejects_incomplete_or_conflicting_records(self):
        rows = grid()
        for bad in ([], rows[:-1], rows + [rows[0]], [dict(rows[0], group="Q"), *rows[1:]],
                    [dict(rows[0], active=2), *rows[1:]],
                    [dict(r, round=r["round"] * 2) for r in rows]):
            with self.assertRaises(ValueError):
                schedule(bad)

    def test_purity_omits_self(self):
        xy = np.array([[0., 0.], [1., 0.], [4., 0.], [6., 0.]])
        labels = np.array(["A", "A", "B", "B"])
        self.assertEqual(_purity(xy, labels, 1), 1.)
        self.assertEqual(_purity(xy, labels, 3), 1 / 3)
        self.assertEqual(_purity(xy, np.arange(4), 1), 0.)

    def test_projection_panel_order_and_leaders(self):
        rows = records()
        fig = projections(rows[:12] + rows[12:][::-1], k=1)
        self.assertEqual(len(fig.axes), 4)
        self.assertIn("P4", fig.axes[3].get_title())
        self.assertIn("100.0%", fig.axes[3].get_title())
        self.assertEqual([t.get_text() for t in fig.axes[3].texts], ["A", "B"])
        self.assertEqual(fig.axes[0].get_aspect(), 1.)

    def test_projection_rejects_ambiguous_input(self):
        rows = records()
        for bad in ([], rows[:-1], rows + [rows[0]], [dict(rows[0], x="nan"), *rows[1:]],
                    [dict(rows[0], label="Q"), *rows[1:]], [dict(rows[0], y=""), *rows[1:]]):
            with self.assertRaises(ValueError):
                projections(bad, k=1)
        for k in (0, 4, 1.5, True):
            with self.assertRaises(ValueError):
                projections(rows, k=k)

    def test_examples_fit(self):
        examples = Path(__file__).resolve().parents[1] / "examples"
        for func in (schedule, projections):
            with (examples / f"{func.__name__}.csv").open(newline="", encoding="utf-8") as f:
                with paper_style():
                    self.assertEqual(outside_labels(func(list(csv.DictReader(f)))), [])


if __name__ == "__main__":
    unittest.main()
