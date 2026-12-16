from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/live2d-creator/scripts"))
from motion_audit import audit, inset, track


class MotionTest(unittest.TestCase):
    def test_joint_translation_and_return(self):
        result = track(dict(mode="join", limit_px=2, samples=[
            [18, 20, 34, 20, 34], [19, 55, 70, 55, 72],
            [20, 10, 25, 13, 29], [21, 20, 34, 20, 34]]))
        self.assertEqual(result["worst_frame"], 20)
        self.assertEqual(result["worst_px"], 5)
        self.assertEqual(result["flagged_frames"], [20])

    def test_rotating_edge_signed_coverage(self):
        result = track(dict(mode="cover", limit_px=2, samples=[
            [8, 120, 40, 110, 40, 1, 0], [9, 40, 120, 40, 110, 0, 5],
            [10, 40, 108, 40, 110, 0, 1], [11, 108, 40, 110, 40, -1, 0]]))
        self.assertEqual(result["worst_px"], -2)
        self.assertEqual(result["flagged_frames"], [10])

    def test_scale_against_main_panel(self):
        dims = dict(source_width=960, panel_width=960, crop_width=204, inset_width=216)
        self.assertEqual(inset(dims)["zoom"], 1.0588)
        report = audit(dict(insets={"weak": dims, "scaled": dict(dims, panel_width=480)}))
        self.assertEqual(report["review"], ["insets/weak"])
        self.assertTrue(report["review_only"])
        self.assertFalse(inset(dict(dims, crop_width=108))["below_minimum"])

    def test_malformed_tracks(self):
        row = [1, 1, 2, 3, 4]
        for samples in ([], [row, row], [row, [3, 1, 2, 3, 4]],
                        [row[:-1]], [[0, float("nan"), 2, 3, 4]]):
            with self.assertRaises(ValueError):
                track(dict(mode="join", limit_px=2, samples=samples))
        with self.assertRaises(ValueError):
            track(dict(mode="cover", limit_px=2, samples=[row + [0, 0]]))
        for data in ({}, {"tracks": {}}, {"unknown": {}}, {"insets": {"bad": {}}}):
            with self.assertRaises(ValueError):
                audit(data)


if __name__ == "__main__":
    unittest.main()
