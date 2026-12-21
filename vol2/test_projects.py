"""Offline invariants and optional checks of the checked-in real runs."""

import json
import unittest
from pathlib import Path

import numpy as np
from PIL import Image

from .dart.run import iou, track
from .layout import DIRS, KEYS, RANGES, SLIDES
from .manila.run import assisted, candidate
from .tycho.data import END, FIRST, LAST, START, WIDTH
from .webb.run import ranking
from .wind.run import regression, split


class Offline(unittest.TestCase):
    def test_homography(self):
        h, keep, errors = assisted()
        self.assertEqual(h.shape, (3, 3))
        self.assertGreaterEqual(keep.sum(), 8)
        self.assertEqual(len(errors), 4)
        self.assertLess(np.median(errors), 30)

    def test_reject_reflection(self):
        xy = np.indices((4, 4)).reshape(2, -1).T * 25.0
        h = np.diag([-1.0, 1.0, 1.0])
        self.assertEqual(candidate((h, xy, xy), (100, 100), (200, 200))[1], 0)

    def test_overlapping_and_self_matches(self):
        boxes = np.array([[0, 0, 5, 5], [1, 1, 6, 6], [10, 10, 15, 15], [20, 20, 25, 25]])
        order, _, unit = ranking(np.array([[1.0, 0], [1.0, 0], [1.0, 1], [0.0, 1]]), 0, boxes)
        self.assertEqual(order, [2, 3])
        np.testing.assert_allclose(np.linalg.norm(unit, axis=1), 1.0)

    def test_group_split(self):
        g = np.repeat(np.arange(20), 4)
        a, b = split(g)
        self.assertFalse(set(g[a]) & set(g[b]))

    def test_regression(self):
        x = np.arange(30.0)[:, None]
        p, score, naive = regression(x, 2 * x[:, 0], np.arange(24), np.arange(24, 30))
        self.assertEqual(len(p), 6)
        self.assertLess(score, naive)

    def test_tracking(self):
        a = np.zeros((80, 80), "uint8")
        a[10:45, 10:45] = 1
        self.assertEqual(iou(a, a), 1)
        self.assertEqual(track(a * 90, a)[1], "ok")
        a[:10, 10:45] = 1
        self.assertEqual(track(a * 90, a)[1], "clipped")
        self.assertEqual(track(a * 0, a)[1], "lost")

    def test_ranges(self):
        self.assertEqual(LAST - FIRST + 1, (END - START) * WIDTH * 4)
        for k, (a, b, c, d) in zip(KEYS, RANGES):
            source = (Path(__file__).parent / k / "run.py").read_text().splitlines()
            self.assertTrue(3 <= b - a + 1 <= 6 and 10 <= d - c + 1 <= 15)
            self.assertTrue(c <= a <= b <= d <= len(source))


class Products(unittest.TestCase):
    def test_measured_results(self):
        m, w, s, d, t = [json.loads((r / "metrics.json").read_text()) for r in DIRS]
        self.assertEqual(m["mode"], "assisted alignment")
        self.assertEqual(len(set([w["query"], *w["neighbors"]])), 5)
        self.assertEqual(len(w["rotation_ids"]), 12)
        self.assertFalse(set(s["train_storms"]) & set(s["test_storms"]))
        self.assertEqual(d["stop"], d["last"][0] + 1)
        self.assertTrue(1 < t["relief_km"] < 3 and 65 < t["width_km"] < 100)

    def test_layer_exports(self):
        for r in DIRS:
            for name in ["equation", "code"]:
                with Image.open(r / f"{name}.png") as pic:
                    self.assertEqual(pic.mode, "RGBA")
                    self.assertEqual(pic.getchannel("A").getextrema(), (0, 255))
        slides = list(SLIDES.glob("*.png"))
        self.assertEqual(len(slides), 7)
        for f in slides:
            with Image.open(f) as im:
                self.assertEqual(im.size, (1080, 1350))
                im.verify()
