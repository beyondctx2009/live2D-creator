import contextlib
import io
from pathlib import Path
import sys
import tempfile
import unittest

import numpy as np
from PIL import Image

skill = Path(__file__).resolve().parents[1] / "skills/live2d-creator"
sys.path.insert(0, str(skill / "scripts"))
from overlay_audit import audit, main


def disc(radius=60, squeeze=1., size=200):
    y, x = np.mgrid[:size, :size] - (size - 1) / 2
    fade = np.clip(1 - np.hypot(x, y) / radius, 0, 1) * 120
    fade[np.hypot(x, y / squeeze) > radius] = 0
    return np.round(fade)


class OverlayAuditTest(unittest.TestCase):
    def test_soft_disc_passes(self):
        report = audit(disc())
        self.assertEqual(report["review"], [])
        self.assertGreater(report["dropped_by_outline"], .2)

    def test_round_gradient_in_a_flat_oval_has_a_hard_rim(self):
        report = audit(disc(squeeze=.4))
        self.assertGreater(report["edge_step"], .5)
        self.assertIn("hard rim", report["review"][0])

    def test_picture_that_cuts_the_overlay(self):
        report = audit(disc()[100:])
        self.assertTrue(any("cut off" in r for r in report["review"]))

    def test_overlay_on_hair(self):
        skin = np.zeros((300, 300))
        skin[50:250, 50:250] = 255
        self.assertEqual(audit(disc(), skin, (50, 50))["review"], [])
        skin[50:150] = 0
        self.assertIn("outside the skin", audit(disc(), skin, (50, 50))["review"][0])
        with self.assertRaises(ValueError):
            audit(disc(), skin, (150, 0))

    def test_empty_overlay(self):
        with self.assertRaises(ValueError):
            audit(np.zeros((5, 5)))

    def test_exit_code(self):
        with tempfile.TemporaryDirectory() as tmp:
            for name, a in (("soft.png", disc()), ("hard.png", disc(squeeze=.4))):
                rgba = np.zeros(a.shape + (4,), np.uint8)
                rgba[..., 3] = a
                Image.fromarray(rgba).save(Path(tmp) / name)
            with contextlib.redirect_stdout(io.StringIO()):
                main([str(Path(tmp) / "soft.png"), "--fail-on-review"])
                with self.assertRaises(SystemExit):
                    main([str(Path(tmp) / "hard.png"), "--fail-on-review"])


if __name__ == "__main__":
    unittest.main()
