"""Compare the exported model at rest with the drawing it was made from.

usage: rest_audit.py drawing.png render.png [--ignore x0,y0,x1,y1 ...] [--sheet differences.png]

Render the exported model with every parameter at its default, in the same framing as the
drawing. A cut-off shadow or a lost scrap hardly changes the percentage, so solid patches
are listed by size. Thin differences along outlines come from resampling.
Requires Pillow, NumPy and SciPy. Nothing is judged by the numbers alone: open the sheet.
"""
import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as nd


def load(path, size=None):
    im = Image.open(path).convert("RGBA")
    if size and im.size != size:
        if abs(im.width / im.height - size[0] / size[1]) > .002:
            raise ValueError("The render has another aspect ratio than the drawing")
        im = im.resize(size, Image.LANCZOS)
    return np.asarray(im).astype(float)


def audit(drawing, render, ignore=(), level=24, patch=5, max_share=.5, max_patch=.005, border=3):
    """Shares are percentages of the opaque drawing. A patch survives an opening of patch x patch px."""
    if drawing.shape != render.shape:
        raise ValueError("Drawing and render differ in size")
    use = nd.binary_erosion(np.pad(drawing[..., 3] > 250, border), iterations=border)[border:-border, border:-border]
    for x0, y0, x1, y1 in ignore:
        use[y0:y1, x0:x1] = False
    total = int(use.sum())
    if not total:
        raise ValueError("No opaque artwork left to compare")
    a = render[..., 3:] / 255
    # Holes in the render count as different, whatever colour lies below them.
    gap = np.maximum(np.abs(drawing[..., :3] - render[..., :3]).max(-1) * a[..., 0], 255 - render[..., 3]) * use
    off = gap > level
    solid = nd.binary_opening(off, np.ones((patch, patch)))
    lab, n = nd.label(nd.binary_dilation(solid, iterations=patch))
    size = nd.sum(solid, lab, range(1, n + 1)) if n else []
    spots = [dict(px=int(s), bounds_xyxy=[b[1].start, b[0].start, b[1].stop, b[0].stop])
             for s, b in zip(size, nd.find_objects(lab))]
    spots.sort(key=lambda s: -s["px"])
    share = 100 * float(off.sum()) / total
    review = []
    if share > max_share:
        review.append(f"{share:.2f} % of the drawing changed")
    review += [f"solid patch of {s['px']} px at {s['bounds_xyxy']}" for s in spots if 100 * s["px"] / total > max_patch]
    return dict(review_only=True, compared_px=total, changed_pct=round(share, 3),
                solid_pct=round(100 * float(solid.sum()) / total, 4), patches=spots[:40], review=review), gap


def sheet(drawing, render, gap, patches, path, pad=60, cell=320, rows=8):
    """Drawing, render and amplified difference of the largest patches."""
    def flat(a):
        k = a[..., 3:] / 255
        return Image.fromarray(np.uint8(a[..., :3] * k + np.array([90, 74, 130]) * (1 - k)))
    views = [flat(drawing), flat(render), Image.fromarray(np.uint8(np.clip(gap * 4, 0, 255))).convert("RGB")]
    patches = patches[:rows]
    out = Image.new("RGB", (3 * cell, max(1, len(patches)) * cell))
    for r, p in enumerate(patches):
        x0, y0, x1, y1 = p["bounds_xyxy"]
        half = max(x1 - x0, y1 - y0) // 2 + pad
        cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
        for c, v in enumerate(views):
            out.paste(v.crop((cx - half, cy - half, cx + half, cy + half)).resize((cell, cell)), (c * cell, r * cell))
    out.save(path)


def box(text):
    values = [int(v) for v in text.split(",")]
    if len(values) != 4 or not (0 <= values[0] < values[2] and 0 <= values[1] < values[3]):
        raise argparse.ArgumentTypeError("Expected x0,y0,x1,y1 in drawing pixels")
    return values


def main(args=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("drawing", type=Path)
    parser.add_argument("render", type=Path)
    parser.add_argument("--ignore", type=box, nargs="*", default=[], metavar="BOX", help="Areas changed on purpose")
    parser.add_argument("--max-share", type=float, default=.5, help="Allowed change in percent")
    parser.add_argument("--max-patch", type=float, default=.005, help="Largest allowed solid patch in percent")
    parser.add_argument("--sheet", type=Path, help="Write close-ups of the largest patches to a new PNG")
    parser.add_argument("--fail-on-review", action="store_true")
    args = parser.parse_args(args)
    try:
        if args.sheet and args.sheet.exists():
            raise ValueError("The sheet already exists")
        drawing = load(args.drawing)
        render = load(args.render, (drawing.shape[1], drawing.shape[0]))
        report, gap = audit(drawing, render, args.ignore, max_share=args.max_share, max_patch=args.max_patch)
        if args.sheet:
            sheet(drawing, render, gap, report["patches"], args.sheet)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print(json.dumps(report, indent=2))
    if args.fail_on_review and report["review"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
