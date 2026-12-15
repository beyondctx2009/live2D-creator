from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/live2d-creator/scripts"))
try:
    import numpy as np
    from PIL import Image
except ImportError as exc:
    raise unittest.SkipTest("Optional seam tests need Pillow and NumPy") from exc
from seam_audit import audit, measure, region


class SeamTest(unittest.TestCase):
    def test_opaque_steps(self):
        data = np.full((12, 8, 4), 255, dtype=np.int16)
        data[:, 2:, 1] = 45
        self.assertEqual(measure(data, None)[0], (12, "vertical", 2, 0))
        self.assertEqual(measure(data.transpose(1, 0, 2), None)[0],
                         (12, "horizontal", 0, 2))

    def test_alpha_and_hidden_rgb(self):
        data = np.full((8, 9, 4), 255, dtype=np.int16)
        data[3:5, 2, 3] = 90
        data[0, :, 3] = 0
        edge, gaps, _, prev = measure(data, None)
        self.assertEqual((edge[0], gaps), (0, 2))
        data[0, :, :3] = 0
        self.assertEqual(measure(data, prev)[2], 0)
        data[:, 7] = 0
        self.assertGreater(measure(data, prev)[2], 0)

    def test_sequence(self):
        with tempfile.TemporaryDirectory() as folder:
            p = Path(folder)
            regions = dict([region("root,0,0,1,1")])
            for i in (10, 9):
                Image.new("RGB", (4, 6), (i * 20, 0, 0)).save(p / f"{i}.png")
            rows = audit(p, regions)["samples"]
            self.assertEqual([r["frame"] for r in rows], ["9.png", "10.png"])
            self.assertIsNone(rows[0]["gap_pixels"])
            self.assertIsNone(rows[0]["change"])
            self.assertEqual(rows[1]["change"], 5)
            (p / "10.png").rename(p / "11.png")
            with self.assertRaisesRegex(ValueError, "Missing"):
                audit(p, regions)

    def test_invalid(self):
        for value in ("a,1,0,0,1", "a,0,0,2,1", "a,0,0,1", ",0,0,1,1"):
            with self.assertRaises(ValueError):
                region(value)
