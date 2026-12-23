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
from rest_audit import audit, main


def picture():
    a = np.zeros((300, 300, 4))
    a[20:280, 20:280] = (230, 225, 245, 255)
    a[100:200, 140:143, :3] = 30
    return a


class RestAuditTest(unittest.TestCase):
    def test_same_picture_passes(self):
        report, _ = audit(picture(), picture())
        self.assertEqual((report["changed_pct"], report["patches"], report["review"]), (0, [], []))

    def test_small_lost_shadow_is_found_below_the_percentage(self):
        a, b = picture(), picture()
        a[200:212, 130:152, :3] = 170
        report, _ = audit(a, b)
        self.assertLess(report["changed_pct"], .5)
        self.assertEqual(len(report["review"]), 1)
        x0, y0, x1, y1 = report["patches"][0]["bounds_xyxy"]
        self.assertTrue(x0 <= 130 and y0 <= 200 and x1 >= 152 and y1 >= 212)
        self.assertEqual(audit(a, b, ignore=[(120, 190, 160, 220)])[0]["review"], [])

    def test_moved_line_is_no_solid_patch(self):
        a, b = picture(), picture()
        b[..., :3] = np.roll(b[..., :3], 1, 1)
        report, _ = audit(a, b)
        self.assertGreater(report["changed_pct"], 0)
        self.assertEqual(report["patches"], [])

    def test_hole_counts_even_with_matching_colour(self):
        b = picture()
        b[60:90, 60:90, 3] = 0
        self.assertEqual(len(audit(picture(), b)[0]["patches"]), 1)

    def test_command_line(self):
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            b = picture()
            b[200:230, 100:130, :3] = 90
            Image.fromarray(np.uint8(picture())).save(t / "a.png")
            Image.fromarray(np.uint8(b)).save(t / "b.png")
            call = [str(t / "a.png"), str(t / "b.png"), "--sheet", str(t / "s.png")]
            with contextlib.redirect_stdout(io.StringIO()), self.assertRaises(SystemExit) as stop:
                main(call + ["--fail-on-review"])
            self.assertEqual(stop.exception.code, 1)
            with Image.open(t / "s.png") as im:
                self.assertEqual(im.size, (960, 320))
            with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as stop:
                main(call)
            self.assertEqual(stop.exception.code, 2)


if __name__ == "__main__":
    unittest.main()
