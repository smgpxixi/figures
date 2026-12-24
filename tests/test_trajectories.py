import csv
from pathlib import Path
import unittest

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from figrecipes.export import outside_labels
from figrecipes.style import paper_style
from figrecipes.trajectories import convergence, events


def _read(name):
    path = Path(__file__).resolve().parents[1] / "examples" / (name + ".csv")
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


class TrajectoryTests(unittest.TestCase):
    def tearDown(self):
        plt.close("all")

    def test_same_round_mean_and_signed_difference(self):
        rows = [
            dict(condition="A", seed=seed, round=t, method=m, role=role, score_pct=y)
            for seed in (1, 2)
            for t in (1, 3, 6, 7)
            for m, role, y in [("B", "baseline", 53 + t), ("F", "focus", 50 + 2*t + seed)]
        ]
        with paper_style():
            fig = convergence(rows[::-1])
            self.assertEqual(outside_labels(fig), [])
        top, gain = fig.axes
        np.testing.assert_array_equal(top.lines[-1].get_xdata(), [1, 3, 6, 7])
        np.testing.assert_allclose(top.lines[-1].get_ydata(), [53.5, 57.5, 63.5, 65.5])
        np.testing.assert_allclose(gain.lines[-1].get_ydata(), [-.5, 1.5, 4.5, 5.5])
        zoom = top.child_axes[0]
        np.testing.assert_array_equal(zoom.lines[-1].get_xdata(), [3, 6, 7])
        np.testing.assert_allclose(zoom.lines[-1].get_ydata(), [57.5, 63.5, 65.5])

    def test_examples_fit_canvas(self):
        with paper_style():
            for renderer in (convergence, events):
                fig = renderer(_read(renderer.__name__))
                self.assertEqual(outside_labels(fig), [])

    def test_events_preserve_seeds_and_positions(self):
        with paper_style():
            fig = events(_read("events"), chance_pct=100 / 3)
            self.assertEqual(outside_labels(fig), [])
        for ax, expected in zip(fig.axes, ([2, 5, 6], [4, 8])):
            centers = [(patch.get_extents().transformed(ax.transData.inverted()).x0 + .42)
                       for patch in ax.patches]
            np.testing.assert_allclose(centers, expected)
            np.testing.assert_allclose(ax.lines[-1].get_ydata(), 100 / 3)

    def test_invalid_inputs(self):
        rows = _read("convergence")
        for bad in ([], rows[:-1], rows + [rows[0]], rows[3::2],
                    [dict(r, role="other") for r in rows],
                    [dict(rows[0], score_pct="nan"), *rows[1:]],
                    [dict(rows[0], score_pct="101"), *rows[1:]]):
            with self.assertRaises(ValueError):
                convergence(bad)
        ev = _read("events")
        for flag in ("1", "2", ""):
            with self.assertRaises(ValueError):
                events([dict(ev[0], event=flag), *ev[1:]])
        with self.assertRaises(ValueError):
            events(ev, chance_pct=-1)
