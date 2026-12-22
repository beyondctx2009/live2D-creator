import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

scripts = Path(__file__).resolve().parents[1] / "skills/live2d-creator/scripts"
sys.path.insert(0, str(scripts))
from turn_audit import audit


class TurnTests(unittest.TestCase):
    def setUp(self):
        self.rows = [[0, 50, 40, 100, 102, 105],
                     [-20, 52, 36, 80, 85, 94],
                     [20, 45, 42, 121, 119, 116],
                     [0, 50, 40, 100, 102, 105]]

    def test_each_eye_uses_its_own_baseline(self):
        result = audit({"samples": self.rows})
        left, right = result["samples"][1:3]
        self.assertEqual([left["eye_l_pct"], left["eye_r_pct"]], [4, -10])
        self.assertEqual([right["eye_l_pct"], right["eye_r_pct"]], [-10, 5])
        self.assertEqual([left["nose_dx"], left["mouth_dx"], left["chin_dx"]], [-20, -17, -11])
        self.assertEqual(result["chin_span_px"], 22)
        self.assertTrue(result["review_only"])
        self.assertFalse(result["review"])

    def test_only_requested_limits(self):
        result = audit({"samples": self.rows, "limits": {"eye_growth_pct": 4, "eye_loss_pct": 10}})
        self.assertEqual(result["review"], [
            dict(sample=2, yaw=20, reason="eye_growth_pct", part="eye_r")])

    def test_stuck_chin_and_drift(self):
        self.rows[1][5] = self.rows[2][5] = 105
        self.rows.insert(2, [0, 50, 40, 101, 106, 105])
        result = audit({"samples": self.rows, "limits": {"min_chin_span_px": 8, "return_px": 1}})
        self.assertEqual([(f["sample"], f["part"]) for f in result["review"]],
                         [(2, "mouth"), (1, "chin"), (3, "chin")])

    def test_incomplete_sweep_and_invalid_data(self):
        for k, v in ((0, 0), (1, 0), (2, -1), (3, float("nan")), (4, True), (5, "105")):
            rows = [r[:] for r in self.rows]
            rows[1][k] = v
            with self.assertRaises(ValueError):
                audit({"samples": rows})
        for rows in (self.rows[:-1], self.rows + [self.rows[2]], self.rows + [[0]]):
            with self.assertRaises(ValueError):
                audit({"samples": rows})
        for limits in ({"max_eye": 1}, {"return_px": -2}, {"eye_loss_pct": float("inf")}):
            with self.assertRaises(ValueError):
                audit({"samples": self.rows, "limits": limits})

    def test_cli_exit_and_json(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "turn.json"
            src.write_text(json.dumps({"samples": self.rows, "limits": {"eye_loss_pct": 8}}),
                           encoding="utf-8-sig")
            cmd = [sys.executable, str(scripts / "turn_audit.py"), str(src)]
            for flags, status in (([], 0), (["--fail-on-review"], 1)):
                p = subprocess.run(cmd + flags, capture_output=True)
                self.assertEqual(p.returncode, status, p.stderr)
                self.assertEqual(len(json.loads(p.stdout)["review"]), 2)
