import json
from pathlib import Path
import sys
import unittest

skill = Path(__file__).resolve().parents[1] / "skills/live2d-creator"
sys.path.insert(0, str(skill / "scripts"))
from hair_audit import audit, measure


class HairAuditTest(unittest.TestCase):
    def test_point_distances_and_interpolation(self):
        points = [[3, 4, 6, 8, 3, 4], [2, 6, 2, 6, -1, 2]]
        self.assertEqual(measure(points), [4.5, 4.5])

    def test_output_cannot_hide_frozen_hair(self):
        poses = dict(face=[24, 0], root=[0, 1], middle=[0, 3], end=[0, 10])
        report = audit(poses, follow=["root", "middle", "end"])
        self.assertEqual(report["review"], [k + ": output only" for k in ("root", "middle", "end")])
        self.assertTrue(report["review_only"])

    def test_separate_checks(self):
        poses = dict(face=[12, 0], root=[0, 0], end=[5, .5], collar=[2, 0])
        self.assertEqual(audit(poses, collar_limit=1)["review"], [
            "root: no head follow", "end: no secondary response", "collar: moved with the head"])
        poses["face"] = [0, 0]
        self.assertEqual(audit(poses, swing=[])["review"], ["face: no measurable head turn"])

    def test_weak_follow(self):
        poses = dict(face=[20, 0], root=[.6, 0], end=[4, 9])
        report = audit(poses, follow=["root", "end"])
        self.assertEqual(report["review"], ["root: weak head follow"])
        self.assertEqual(report["follow_ratio"], dict(root=.03, end=.2))
        self.assertEqual(audit(poses, min_follow=0)["review"], [])
        self.assertEqual(len(audit(poses, follow=["root", "end"], min_follow=.5)["review"]), 2)

    def test_invalid_inputs(self):
        for sample in ([], [-1, 2], [True, 1], [float("inf"), 1], [[0, 1, 2]],
                       [[1, 2, 3, 4, 5, float("nan")]]):
            with self.assertRaises(ValueError):
                measure(sample)
        for options in (dict(epsilon=-1), dict(collar_limit=1), dict(follow=["face"]),
                        dict(swing=["missing"]), dict(min_follow=1.5),
                        dict(min_follow=float("nan")), dict(collar_limit=float("nan"))):
            with self.assertRaises(ValueError):
                audit(dict(face=[4, 0], root=[3, 0], end=[1, 2]), **options)

    def test_guide_example(self):
        guide = (skill / "references/hair.md").read_text(encoding="utf-8")
        poses = json.loads(guide.split("```json")[1].split("```")[0])
        result = audit(poses, follow=["root", "middle", "end"], swing=["middle", "end"],
                       collar_limit=1)
        self.assertEqual(result["review"], [])
        self.assertEqual(result["p90_px"]["end"]["head"], 4)


if __name__ == "__main__":
    unittest.main()
