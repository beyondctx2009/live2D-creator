import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/live2d-creator/scripts"))
from reveal_audit import audit


class RevealTest(unittest.TestCase):
    def test_hidden_rgb_and_multiple_targets(self):
        with tempfile.TemporaryDirectory() as tmp:
            b, a, c = (Path(tmp) / (x + ".png") for x in "bac")
            im = Image.new("RGBA", (7, 4), (255, 211, 200, 255))
            im.putpixel((4, 1), (255, 211, 200, 0))
            im.putpixel((5, 1), (255, 211, 200, 244))
            im.save(b)
            mask = Image.new("L", im.size, 0)
            mask.putpixel((2, 2), 255)
            mask.save(a)
            mask.paste(255, (4, 1, 6, 2))
            mask.save(c)
            report = audit(b, [a, c])
            self.assertFalse(report["coverage_ok"])
            self.assertEqual(report["checks"][1]["bounds_xyxy"], [4, 1, 6, 2])
            self.assertEqual(audit(b, [c], 240)["checks"][0]["missing"], 1)
            self.assertTrue(audit(b, [a])["visual_review_required"])
            self.assertTrue(audit(b, [a])["coverage_ok"])

    def test_invalid_evidence(self):
        with tempfile.TemporaryDirectory() as tmp:
            b, a = (Path(tmp) / (x + ".png") for x in "ba")
            Image.new("RGBA", (3, 4)).save(b)
            for image in [Image.new("RGB", (3, 4)), Image.new("L", (3, 4)),
                          Image.new("L", (4, 3), 255)]:
                image.save(a)
                with self.assertRaises(ValueError):
                    audit(b, [a])
            with self.assertRaises(ValueError):
                audit(a, [a])
