import contextlib
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest

import numpy as np
from PIL import Image, ImageDraw

skill = Path(__file__).resolve().parents[1] / "skills/live2d-creator"
sys.path.insert(0, str(skill / "scripts"))
from cutout import cut, left_below, luma, register, straight_share

INK, CLOTH, CHARM = (34, 18, 44, 255), (205, 196, 232, 255), (250, 226, 150, 255)
# Hand drawn around the charm, up to 4 px off its outline to either side.
ROUGH = [[[110 + (25.5 + o) * float(np.cos(t)), 100 + (35.5 + o) * float(np.sin(t))]
          for t, o in zip(np.linspace(0, 2 * np.pi, 13)[:-1], [4, -3, 3, -4, 2, 4, -3, 4, -2, 3, -4, 3])]]


def cloth():
    """A striped cloth. This is what the charm hides."""
    im = Image.new("RGBA", (220, 200), CLOTH)
    d = ImageDraw.Draw(im)
    for x in range(10, 220, 24):
        d.line((x, 0, x - 8, 200), fill=(160, 146, 206, 255), width=3)
    return im


def drawing():
    im = cloth()
    ImageDraw.Draw(im).ellipse((85, 65, 135, 135), fill=CHARM, outline=INK, width=3)
    return im


class CutoutTest(unittest.TestCase):
    def run_plan(self, folder, part, **extra):
        folder = Path(folder)
        drawing().save(folder / "full.png")
        plan = dict(image="full.png", scale=1, parts=[dict(dict(name="Charm", shape=ROUGH, reveal=60), **part)], **extra)
        (folder / "plan.json").write_text(json.dumps(plan), encoding="utf-8")
        with contextlib.redirect_stdout(io.StringIO()):
            return cut(folder / "plan.json", folder / "out")

    def test_rough_shape_follows_the_drawn_line(self):
        with tempfile.TemporaryDirectory() as t:
            report = self.run_plan(t, {})
            part = report["parts"][0]
            self.assertLess(report["rebuilt_over_24"], 60)
            self.assertLess(part["straight_border"], .3)
            layer = np.asarray(Image.open(Path(t) / "out/Charm.png")).astype(float)[..., 3]
            solid = np.zeros((200, 220), bool)
            solid[part["y"]:part["y"] + part["height"], part["x"]:part["x"] + part["width"]] = layer > 200
            y, x = np.mgrid[:200, :220]
            charm = ((x - 110) / 25.5) ** 2 + ((y - 100) / 35.5) ** 2 <= 1
            im = Image.new("1", (220, 200))
            ImageDraw.Draw(im).polygon([tuple(p) for p in ROUGH[0]], fill=1)
            match = lambda m: (m & charm).sum() / (m | charm).sum()
            self.assertGreater(match(solid), .93)
            self.assertGreater(match(solid), match(np.asarray(im)))

    def test_plate_fills_what_the_part_was_hiding(self):
        with tempfile.TemporaryDirectory() as t:
            cloth().save(Path(t) / "plate.png")
            plates = dict(clean=dict(image="plate.png", box=[0, 0, 220, 200], register=False))
            report = self.run_plan(t, dict(plate=["clean"]), plates=plates)
            self.assertLess(report["rebuilt_over_24"], 60)
            base = np.asarray(Image.open(Path(t) / "out/Base.png").convert("RGB")).astype(int)
            wanted = np.asarray(cloth().convert("RGB")).astype(int)
            self.assertLess((np.abs(base - wanted).max(-1) > 24).mean(), .002)
            self.assertLess(report["parts"][0]["left_below"], .1)

    def test_a_plate_that_still_shows_the_part_is_reported(self):
        with tempfile.TemporaryDirectory() as t:
            # The picture tool left the charm in the background it was asked to clean.
            drawing().save(Path(t) / "plate.png")
            plates = dict(clean=dict(image="plate.png", box=[0, 0, 220, 200], register=False))
            report = self.run_plan(t, dict(plate=["clean"]), plates=plates)
            # Nothing is wrong at rest. Only the picture below the part tells.
            self.assertLess(report["rebuilt_over_24"], 60)
            self.assertGreater(report["parts"][0]["left_below"], .5)

    def test_half_a_copy_counts_as_half(self):
        piece = np.asarray(drawing()).astype(float)[60:141, 80:141].copy()
        y, x = np.mgrid[60:141, 80:141]
        piece[..., 3] = 255 * (((x - 110) / 25.5) ** 2 + ((y - 100) / 35.5) ** 2 <= 1)
        below = np.asarray(cloth()).astype(float)[60:141, 80:141].copy()
        self.assertLess(left_below(piece, below), .1)
        below[:41] = piece[:41]
        self.assertTrue(.3 < left_below(piece, below) < .7)

    def test_without_a_plate_no_trace_of_the_part_is_left(self):
        with tempfile.TemporaryDirectory() as t:
            self.run_plan(t, {})
            base = np.asarray(Image.open(Path(t) / "out/Base.png").convert("RGB")).astype(int)
            self.assertFalse((base.max(-1) < 90).any())
            self.assertFalse((base[..., 0] - base[..., 2] > 20).any())

    def test_only_cuts_through_artwork_count_as_straight(self):
        im = cloth()
        ImageDraw.Draw(im).rectangle((60, 40, 160, 160), fill=CHARM, outline=INK, width=3)
        tone = luma(np.asarray(im).astype(float))
        whole = np.ones(tone.shape, bool)
        alpha = np.zeros(tone.shape)
        alpha[40:161, 60:161] = 255
        # The part ends on the lines the artist drew.
        self.assertLess(straight_share(alpha, whole, tone), .05)
        # The same box, 12 px wider on two sides, cuts through the cloth.
        alpha[28:173, 60:161] = 255
        self.assertGreater(straight_share(alpha, whole, tone), .3)

    def test_existing_output_is_kept(self):
        with tempfile.TemporaryDirectory() as t:
            (Path(t) / "out").mkdir()
            (Path(t) / "out/mine.txt").write_text("keep", encoding="utf-8")
            with self.assertRaises(SystemExit):
                self.run_plan(t, {})
            self.assertEqual([p.name for p in (Path(t) / "out").iterdir()], ["mine.txt"])

    def test_shifted_plate_is_lined_up(self):
        rng = np.random.default_rng(1)
        im = Image.new("RGB", (640, 640), "white")
        d = ImageDraw.Draw(im)
        for _ in range(260):
            x, y = rng.integers(0, 640, 2)
            r = int(rng.integers(6, 30))
            d.ellipse((x - r, y - r, x + r, y + r), fill=tuple(int(v) for v in rng.integers(60, 250, 3)), outline=(30, 20, 40), width=2)
        source = np.dstack([np.asarray(im).astype(float), np.full((640, 640), 255.)])
        # The plate really starts at (7, 5), the plan says (0, 0).
        box, left, share = register(source, im.crop((7, 5, 607, 605)), [0, 0, 600, 600])
        self.assertLess(np.abs(box - [7, 5, 607, 605]).max(), 1.5)
        self.assertGreater(share, .5)


if __name__ == "__main__":
    unittest.main()
