import hashlib
import json
from pathlib import Path
import tempfile
import unittest

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from figrecipes import paper_style
from verify import check
from figrecipes.export import export, outside_labels


class ExportTests(unittest.TestCase):
    def tearDown(self):
        plt.close("all")

    def test_context_restored(self):
        original = matplotlib.rcParams["font.size"]
        with paper_style():
            self.assertEqual(matplotlib.rcParams["font.size"], 8)
        self.assertEqual(matplotlib.rcParams["font.size"], original)

    def test_manifest_and_hash(self):
        with tempfile.TemporaryDirectory() as temp, paper_style():
            root = Path(temp)
            csv = root / "data.csv"
            csv.write_text("x,y\n1,1\n")
            fig, ax = plt.subplots(figsize=(3.35, 2), layout="constrained")
            ax.plot([1, 2], [2, 3])
            export(fig, root / "plot", entry=__file__, inputs=[csv], dpi=90, seed=42,
                   formats=("pdf", "png", "svg"))
            data = json.loads((root / "plot.json").read_text(encoding="utf-8"))
            self.assertNotIn(str(root), json.dumps(data))
            self.assertEqual(data["seed"], 42)
            self.assertEqual(data["width_height_in"], [3.35, 2])
            self.assertEqual(len(data["output_sha256"]), 3)
            for k, v in data["output_sha256"].items():
                self.assertEqual(hashlib.sha256((root / k).read_bytes()).hexdigest(), v)

    def test_verify_detects_changes(self):
        with tempfile.TemporaryDirectory() as temp, paper_style():
            root = Path(temp)
            source = root / "input.csv"
            source.write_text("1,2")
            fig, ax = plt.subplots()
            ax.plot([1, 2])
            code = Path(__file__).resolve().parents[1]
            export(fig, root / "plot", entry=code / "make_figures.py", inputs=[source],
                   formats=("png",), dpi=80)
            record = root / "plot.json"
            self.assertEqual(check(record, code, root), [])
            source.write_text("1,3")
            self.assertEqual(len(check(record, code, root)), 1)
            (root / "plot.png").unlink()
            self.assertEqual(len(check(record, code, root)), 2)

    def test_outside_text(self):
        with tempfile.TemporaryDirectory() as temp:
            fig, ax = plt.subplots()
            fig.text(1.1, .6, "outside")
            self.assertIn("outside", outside_labels(fig))
            with self.assertRaises(ValueError):
                export(fig, Path(temp) / "bad", entry=__file__)
            self.assertFalse(list(Path(temp).iterdir()))
