"""Small offline checks. No NASA downloads, scores or images persist."""

import contextlib
import io
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import h5py
import numpy as np
from PIL import Image

import common
from flood.baseline import change
from flood.evaluate import compare
from lights import export
from lights.baseline import anomalies
from lights.prepare import FIELD, quality, read
from mars.evaluate import confusion, scores
from mars.train import predict, train


class SmokeTests(unittest.TestCase):
    def test_water_change(self):
        a = np.full((5, 1, 6), 10.0)
        a[4] = 0
        a[3] = 20
        a[3, 0, 1] = 5  # lake
        a[4, 0, 2] = 2  # cloudy before
        b = a.copy()
        b[3] = 5
        b[4, 0, 3] = 8  # shadow after
        b[1, 0, 4] = np.nan
        b[1, 0, 5] = b[3, 0, 5] = 0
        gain, valid = change(a, b)
        self.assertEqual(gain.tolist(), [[True, False, False, False, False, False]])
        self.assertEqual(valid.sum(), 2)

    def test_opera_overlap(self):
        g = np.array([True, True, False, True])
        results, *_ = compare(g, np.ones(4, bool), np.array([0, 0, 0, 255]), np.array([2, 0, 1, 1]))
        self.assertEqual(results["overlap"], 3)
        self.assertAlmostEqual(results["gain_iou"], 1 / 3)

    def test_ignore_and_absent_classes(self):
        truth = np.array([0, 1, 1, 255])
        matrix = confusion(truth, np.array([0, 1, 0, 3]))
        self.assertEqual(matrix.sum(), 3)
        self.assertEqual(scores(matrix)["mean_iou"], 0.5)
        self.assertIsNone(scores(matrix)["iou"]["Large rock"])

    def test_training(self):
        image = np.arange(256, dtype=np.uint8).reshape(16, 16)
        mask = image // 64
        mask[0] = 255
        model = train([(None, image, mask)])
        self.assertEqual(predict(model, image).shape, mask.shape)
        self.assertEqual(list(model.classes_), [0, 1, 2, 3])

    def test_missing_is_not_a_drop(self):
        before = np.full((5, 3), 12.0)
        after = np.array([[2.0, np.nan, 3.0], [1.0, np.nan, np.nan]])
        *_, eligible, flagged = anomalies(before, after)
        self.assertEqual(eligible.tolist(), [True, False, False])
        self.assertEqual(flagged.tolist(), [True, False, False])

    def test_black_marble_quality(self):
        cloud = np.array([50, 51, 114, 306, 562, 65535, 50, 50, 50])
        lights = quality(
            np.array([0, 2, 2, 2, 2, 2, -999.9, 2, 2]), np.arange(9) == 7, cloud, np.arange(9) == 8
        )
        self.assertEqual(lights[0], 0)
        self.assertTrue(np.isnan(lights[1:]).all())

    def test_lights_pipeline_in_temp_folder(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "carousel").mkdir()
            for name, level in [("pre", 14.0), ("post", 1.0)]:
                with h5py.File(root / name, "w") as f:
                    group = f.create_group(FIELD)
                    for key, value in zip(
                        [
                            "DNB_BRDF-Corrected_NTL",
                            "Mandatory_Quality_Flag",
                            "QF_Cloud_Mask",
                            "Snow_Flag",
                        ],
                        [level, 0, 50, 0],
                    ):
                        group.create_dataset(
                            key,
                            (2400, 2400),
                            fillvalue=value,
                            dtype="f4" if key.startswith("DNB") else "u2",
                        )
            self.assertEqual(read(root / "pre").shape, (180, 540))
            with (
                patch.object(common, "OUT", root),
                patch.multiple(
                    export,
                    DATA=root,
                    OUT=root,
                    FILES=["pre"] * 13 + ["post"] * 5,
                    download=lambda: None,
                ),
                contextlib.redirect_stdout(io.StringIO()),
            ):
                export.main()
            for name in ["carousel/lights", "lights-coverage", "lights-series"]:
                with Image.open(root / f"{name}.png") as pic:
                    self.assertEqual(pic.width, 1080)
                    pic.verify()
