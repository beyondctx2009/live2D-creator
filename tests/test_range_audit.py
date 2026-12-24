import contextlib
import io
from pathlib import Path
import sys
import tempfile
import unittest

import numpy as np

skill = Path(__file__).resolve().parents[1] / "skills/live2d-creator"
sys.path.insert(0, str(skill / "scripts"))
from range_audit import audit, main


class FakeCore:
    """Three stacked parts behaving like Cubism Core: hidden outside their keys, orders cut to whole numbers."""

    parameters = ["Turn", "Lid", "Outfit"]
    parts = ["Face", "Hair", "Lash"]
    count = 3
    low, high, default = np.array([-45., 0, 0]), np.array([45., 1, 1]), np.array([0., 1, 1])

    def __init__(self, keys=30., spare=0., limit=45.):
        self.keys, self.spare = keys, spare
        self.low, self.high = np.array([-limit, 0, 0]), np.array([limit, 1, 1])

    def pose(self, values):
        turn, lid, outfit = values
        opacity = np.array([1., 1, np.clip((lid - .1) / .01, 0, 1)])
        if abs(turn) > self.keys:
            opacity[0] = 0
        if outfit < .5:
            opacity[1] = 0
        # Blending equal values between two keys can end a hair below them.
        slip = 1e-4 if turn % 10 else 0
        order = np.floor(np.array([500, 500, 500]) + self.spare - np.array([0, 0, slip])).astype(int)
        return opacity, order, np.argsort(np.argsort(order, kind="stable"), kind="stable")


class RangeAuditTest(unittest.TestCase):
    def test_part_that_leaves_its_keys(self):
        report = audit(FakeCore(spare=.5), ignore=["Outfit"], poses=50)
        self.assertEqual([v["parameter"] for v in report["vanishing"]], ["Turn"])
        self.assertEqual(report["vanishing"][0]["all_visible"], [-30, 30])
        self.assertEqual(report["vanishing"][0]["parts"], ["Face"])
        self.assertEqual(report["slipping"], [])
        self.assertIn("vanish outside -30 to 30", report["review"][0])

    def test_limits_at_the_last_key_pass_and_a_fade_is_fine(self):
        report = audit(FakeCore(spare=.5, limit=30.), ignore=["Outfit"], poses=50)
        self.assertEqual(report["review"], [])

    def test_switch_is_listed_unless_ignored(self):
        report = audit(FakeCore(spare=.5, limit=30.), poses=50)
        self.assertEqual(report["vanishing"][0]["parameter"], "Outfit")
        with self.assertRaises(ValueError):
            audit(FakeCore(), ignore=["Hat"])

    def test_draw_order_that_is_rounded_down(self):
        report = audit(FakeCore(limit=30.), ignore=["Outfit"], poses=200)
        self.assertEqual([s["part"] for s in report["slipping"]], ["Lash"])
        self.assertGreater(report["slipping"][0]["reordered"], 0)
        self.assertIn("rounded down", report["review"][0])

    def test_folder_without_a_model(self):
        with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit) as stop:
                main([tmp, "--core", str(Path(tmp) / "none.dll")])
            self.assertEqual(stop.exception.code, 2)


if __name__ == "__main__":
    unittest.main()
