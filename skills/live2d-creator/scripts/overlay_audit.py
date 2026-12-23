"""Check blush, gloom shades and other soft overlays for hard edges before they are exported.

usage: overlay_audit.py blush.png shade.png ... [--skin skin.png --at x,y] [--fail-on-review]

A soft overlay must fade to nothing before its own edge and before the edge of its picture.
PSD2Live 3.8.3 outlines a layer at about 45 % of its strongest opacity and drops the fainter
rest, so an overlay that is fine as a PNG can still get a hard rim in the model. The report
says how much would be lost. With --skin, a mask in which skin is opaque, it also counts
overlay pixels that lie on hair, eyes or background.
Requires Pillow, NumPy and SciPy. Render every expression from the exported model as well.
"""
import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as nd

CUT = .45  # share of the strongest opacity below which PSD2Live drops pixels


def audit(alpha, skin=None, at=(0, 0), max_step=.15, max_off_skin=.02):
    """alpha: 0..255. Steps are shares of the strongest opacity."""
    alpha = np.asarray(alpha, float)
    top = float(alpha.max(initial=0))
    if top < 1:
        raise ValueError("The overlay is empty")
    seen = alpha > 0
    around = np.pad(seen, 1)
    rim = seen & ~nd.binary_erosion(around, np.ones((3, 3)))[1:-1, 1:-1]
    # The strongest pixel next to a fully clear one, ignoring a few stray pixels.
    step = float(np.percentile(alpha[rim], 98)) / top
    border = float(max(alpha[0].max(), alpha[-1].max(), alpha[:, 0].max(), alpha[:, -1].max())) / top
    lost = float(alpha[alpha < CUT * top].sum() / alpha.sum())
    report = dict(strongest_opacity=round(top / 255, 3), edge_step=round(step, 3), picture_border=round(border, 3),
                  dropped_by_outline=round(lost, 3))
    review = []
    if step > max_step:
        review.append(f"hard rim: the edge starts at {step:.0%} of the strongest opacity")
    if border > .02:
        review.append(f"cut off by the edge of the picture at {border:.0%} of the strongest opacity")
    if skin is not None:
        x, y = at
        h, w = alpha.shape
        if x < 0 or y < 0 or y + h > skin.shape[0] or x + w > skin.shape[1]:
            raise ValueError("The overlay lies outside the skin mask")
        off = float(alpha[np.asarray(skin)[y:y + h, x:x + w] < 128].sum() / alpha.sum())
        report["off_skin"] = round(off, 3)
        if off > max_off_skin:
            review.append(f"{off:.0%} of the overlay lies outside the skin")
    report["review"] = review
    return report


def point(text):
    values = [int(v) for v in text.split(",")]
    if len(values) != 2:
        raise argparse.ArgumentTypeError("Expected x,y in mask pixels")
    return values


def main(args=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("overlay", type=Path, nargs="+", help="RGBA pictures of soft overlays, no lines or stickers")
    parser.add_argument("--skin", type=Path, help="Mask picture, opaque where skin shows")
    parser.add_argument("--at", type=point, default=(0, 0), metavar="X,Y", help="Place of the overlay in the mask")
    parser.add_argument("--max-step", type=float, default=.15)
    parser.add_argument("--fail-on-review", action="store_true")
    args = parser.parse_args(args)
    if args.skin and len(args.overlay) > 1:
        parser.error("Check one overlay at a time with --skin")
    try:
        skin = np.asarray(Image.open(args.skin).convert("RGBA"))[..., 3] if args.skin else None
        report = {p.name: audit(np.asarray(Image.open(p).convert("RGBA"))[..., 3], skin, args.at, args.max_step)
                  for p in args.overlay}
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print(json.dumps(dict(review_only=True, overlays=report), indent=2))
    if args.fail_on_review and any(r["review"] for r in report.values()):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
