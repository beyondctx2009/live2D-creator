import json
from math import sin
from pathlib import Path
import sys
import tempfile
import unittest

skill = Path(__file__).resolve().parents[1] / "skills/live2d-creator"
sys.path.insert(0, str(skill / "scripts"))
from cloth_audit import audit, main


def part(size, lag=0., speed=.2, swings=True, n=120):
    root = [[100 + 5 * sin(.1 * i), 50.] for i in range(n)]
    return dict(root=root, tip=[[r[0] + size * sin(speed * i - lag), 150.] for i, r in enumerate(root)], swings=swings)


class ClothAuditTest(unittest.TestCase):
    def test_body_motion_does_not_count_as_swing(self):
        report = audit(dict(parts=dict(skirt=part(0), tassel=part(6))))
        self.assertEqual(report["review"], ["skirt: does not swing (0.00 px)"])
        self.assertGreater(report["parts"]["skirt"]["root_px"], 5)

    def test_leaning_body_is_taken_out(self):
        lean = part(9)
        self.assertEqual(audit(dict(parts=dict(skirt=lean)))["review"], [])
        self.assertEqual(audit(dict(parts=dict(skirt=dict(lean, still=lean["tip"]))))["review"], ["skirt: does not swing (0.00 px)"])
        with self.assertRaises(ValueError):
            audit(dict(parts=dict(skirt=dict(lean, still=lean["tip"][:20]))))

    def test_one_sheet_is_reported(self):
        same = {k: part(6) for k in ("skirt", "belt", "tassel")}
        self.assertIn("most parts swing in step, as if they were one layer", audit(dict(parts=same))["review"])
        own = dict(skirt=part(6), belt=part(6, .9), tassel=part(6, .4, .31))
        self.assertEqual(audit(dict(parts=own))["review"], [])

    def test_rigid_part_and_outputs(self):
        outputs = dict(weak=dict(range=[-1, 1], values=[.06, -.05, 0]), stuck=dict(range=[-1, 1], values=[1, 1, 0, .5]), good=dict(range=[0, 1], values=[0, .6]))
        report = audit(dict(parts=dict(arm=part(4, swings=False)), outputs=outputs))
        self.assertEqual(len(report["review"]), 3)
        self.assertTrue(report["review"][0].startswith("arm: expected to stay rigid"))
        self.assertIn("weak: physics uses 6% of the range", report["review"])
        self.assertIn("stuck: stuck at the limit in 50% of the frames", report["review"])

    def test_bad_input(self):
        for bad in ({}, dict(parts={}), dict(parts=dict(a=dict(root=[[0, 0]], tip=[[0, 0]])))):
            with self.assertRaises(ValueError):
                audit(bad)
        uneven = dict(parts=dict(a=part(3), b=part(3, n=60)))
        with self.assertRaises(ValueError):
            audit(uneven)

    def test_command_line(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "p.json"
            f.write_text(json.dumps(dict(parts=dict(skirt=part(0)))), encoding="utf-8")
            self.assertEqual(main([str(f)]), 0)
            self.assertEqual(main([str(f), "--fail-on-review"]), 1)
            f.write_text("{}", encoding="utf-8")
            self.assertEqual(main([str(f)]), 2)


if __name__ == "__main__":
    unittest.main()
