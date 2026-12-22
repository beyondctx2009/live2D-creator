import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np
from PIL import Image

skill = Path(__file__).resolve().parents[1] / "skills/live2d-creator"
sys.path.insert(0, str(skill / "scripts"))
from blink_audit import audit

EYE = {"eye": (0, 0, 1, 1)}


def face(lid=0.):
    """A 64x64 eye with hair on the left. The lid edge may sit between pixels."""
    a = np.zeros((64, 64, 4), np.float32)
    a[:] = 250, 220, 210, 255
    y, x = np.mgrid[:64, :64]
    a[16:48, 16:56, :3] = np.stack([90 + 3 * x, 60 + 4 * y, 200 - 2 * x], 2)[16:48, 16:56]
    cover = np.clip(16 + lid - y[:, 0], 0, 1)[:, None, None]
    a[16:48, 16:56, :3] = (a * (1 - cover) + np.float32([250, 220, 210, 255]) * cover)[16:48, 16:56, :3]
    a[:, :12, :3] = 70, 60, 140
    return a


class BlinkTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        self.frames = self.folder / "frames"
        self.frames.mkdir()

    def save(self, rows):
        for old in self.frames.glob("*.png"):
            old.unlink()
        for i, a in enumerate(rows):
            Image.fromarray(np.round(a).astype(np.uint8), "RGBA").save(self.frames / f"{i:04}.png")

    def mask(self, box=(0, 0, 12, 64), size=(64, 64), mode="L"):
        im = Image.new(mode, size, 0)
        if box:
            im.paste(255 if mode == "L" else (255, 255, 255), box)
        path = self.folder / "hair.png"
        im.save(path)
        return path

    def test_lid_over_hair_is_reported(self):
        rows = [face(k) for k in (0, 8, 16, 32)]
        self.save(rows)
        self.assertEqual(audit(self.frames, self.mask())["covered"], [])
        rows[2][20:30, 9:12, :3] = 250, 220, 210
        self.save(rows)
        report = audit(self.frames, self.mask())
        self.assertEqual(report["covered"], [dict(frame="0002.png", changed_px=30,
                                                  bounds_xyxy=[9, 20, 12, 30])])
        self.assertTrue(report["review"])
        self.assertFalse(audit(self.frames, self.mask(), max_changed=30)["review"])

    def test_crossfade_is_reported(self):
        a, b = face(0), face(32)
        self.save([a, a, a * .5 + b * .5, b, b])
        report = audit(self.frames, eyes=EYE)
        self.assertEqual([r["frame"] for r in report["mixed"]], ["0002.png"])
        self.assertAlmostEqual(report["mixed"][0]["weight"], .5, places=1)

    def test_moving_lids_and_hard_swaps_pass(self):
        for steps in (np.arange(0, 32, 4), np.arange(0, 10, .5), np.arange(0, 32, 1.5),
                      [0, 0, 32, 32, 0]):
            self.save([face(float(k)) for k in steps])
            self.assertEqual(audit(self.frames, eyes=EYE)["mixed"], [], list(steps))

    def test_hidden_rgb_is_ignored(self):
        rows = [face() for _ in range(3)]
        for i, a in enumerate(rows):
            a[:8, :8] = 80 * i, 0, 0, 0
        self.save(rows)
        self.assertFalse(audit(self.frames, self.mask(), EYE)["review"])

    def test_invalid_inputs(self):
        self.save([face()] * 3)
        with self.assertRaises(ValueError):
            audit(self.frames, self.mask(None))
        with self.assertRaises(ValueError):
            audit(self.frames, self.mask(size=(63, 64)))
        with self.assertRaises(ValueError):
            audit(self.frames, self.mask(mode="RGB"))
        for options in ({}, dict(eyes=EYE, tolerance=0), dict(eyes={"eye": (0, 0, .05, .05)})):
            with self.assertRaises(ValueError):
                audit(self.frames, **options)
        self.save([face()] * 4)
        (self.frames / "0002.png").unlink()
        with self.assertRaises(ValueError):
            audit(self.frames, eyes=EYE)


if __name__ == "__main__":
    unittest.main()
