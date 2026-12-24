from pathlib import Path
import sys
import tempfile
import unittest

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/live2d-creator/scripts"))
from speck_audit import audit, marks, sheet


def picture(lock, crumbs=0):
    """A light blouse with a dark lock in front. Crumbs of its outline stay on the blouse."""
    a = np.full((200, 300), 220, np.uint8)
    a[:, lock:lock + 40] = 90
    for i in range(crumbs):
        a[20 + 15 * i:26 + 15 * i, 140:143] = 20
    return a


class SpeckAuditTest(unittest.TestCase):
    def test_same_pictures_are_clean(self):
        old = [picture(100), picture(60)]
        report, _ = audit(old, old)
        self.assertEqual(report["review"], [])
        self.assertEqual([p["marks"] for p in report["poses"]], [0, 0])

    def test_crumbs_left_behind_by_a_moving_part(self):
        # At rest the crumbs lie under the lock's edge and nothing shows.
        report, _ = audit([picture(105), picture(60)], [picture(105), picture(60, 8)])
        self.assertEqual(report["rest_marks"], 0)
        self.assertEqual(report["poses"][1]["marks"], 8)
        self.assertEqual(len(report["review"]), 1)
        self.assertAlmostEqual(report["poses"][1]["worst"][0]["x"], 141, delta=21)

    def test_detail_restored_at_rest_is_not_held_against_the_poses(self):
        report, _ = audit([picture(60), picture(50)], [picture(60, 6), picture(50, 6)])
        self.assertEqual(report["rest_marks"], 6)
        self.assertEqual(report["review"], [])

    def test_large_changes_and_moved_lines_do_not_count(self):
        self.assertEqual(marks(picture(100), picture(60))[1], 0)
        old, new = picture(200), picture(200)
        old[:, 50:53], new[:, 52:55] = 20, 20
        self.assertEqual(marks(old, new)[1], 0)

    def test_rejects_different_sets(self):
        with self.assertRaises(ValueError):
            audit([picture(60)], [picture(60), picture(50)])
        with self.assertRaises(ValueError):
            marks(picture(60), picture(60)[:100])

    def test_sheet(self):
        with tempfile.TemporaryDirectory() as tmp:
            files = [[Path(tmp) / f"{n}{i}.png" for i in range(2)] for n in "on"]
            data = [[picture(105), picture(60)], [picture(105), picture(60, 8)]]
            for fs, ds in zip(files, data):
                for f, d in zip(fs, ds):
                    Image.fromarray(d).save(f)
            report, _ = audit(*data)
            sheet(*files, report["poses"], Path(tmp) / "s.png")
            with Image.open(Path(tmp) / "s.png") as im:
                self.assertEqual(im.width, 640)


if __name__ == "__main__":
    unittest.main()
