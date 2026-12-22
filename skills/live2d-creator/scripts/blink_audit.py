"""Check blink renders for covered foreground art and half-transparent eye swaps."""
import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

from seam_audit import region


def frames(folder):
    paths = sorted((p for p in folder.glob("*.png") if p.stem.isdecimal()),
                   key=lambda p: (int(p.stem), p.name))
    if len(paths) < 3:
        raise ValueError("Need numbered PNGs from open to shut, such as 0000.png")
    first = int(paths[0].stem)
    if [int(p.stem) for p in paths] != list(range(first, first + len(paths))):
        raise ValueError("Missing or duplicate frame number")
    return paths


def load(path, size=None):
    with Image.open(path) as im:
        if size and im.size != size:
            raise ValueError(f"Canvas changed at {path.name}")
        a = np.asarray(im.convert("RGBA")).astype(np.float32)
    # Ignore RGB hidden under transparent pixels.
    a[:, :, :3] *= a[:, :, 3:] / 255
    return a


def solid(mask):
    """Drop thin outlines but keep the full width of broad areas.

    The middle line of a moving edge alone would look like a perfect mix.
    """
    im = Image.fromarray(mask.astype(np.uint8) * 255)
    return np.asarray(im.filter(ImageFilter.MinFilter(5)).filter(ImageFilter.MaxFilter(5))) > 0


def blend(tiles, i, window, tolerance):
    """Best fit of frame i as a mix of an earlier and a later frame. 0 is a perfect mix."""
    best = None
    least = max(16, tiles[i].shape[0] * tiles[i].shape[1] // 500)
    for a in range(max(0, i - window), i):
        for b in range(i + 1, min(len(tiles), i + window + 1)):
            area = solid(np.abs(tiles[a] - tiles[b]).max(axis=2) > tolerance)
            if area.sum() < least:
                continue
            span = (tiles[a] - tiles[b])[area]
            part = (tiles[i] - tiles[b])[area]
            power = float((span * span).sum())
            weight = float((part * span).sum()) / power
            if not .1 < weight < .9:
                continue
            rest = float(np.sqrt(((part - weight * span) ** 2).sum() / power))
            if best is None or rest < best[0]:
                best = rest, weight, a, b
    return best


def audit(folder, protect=None, eyes=None, tolerance=24, max_changed=0, window=4, residual=.25):
    if not protect and not eyes:
        raise ValueError("Supply --protect, --eye or both")
    if not 1 <= tolerance <= 254 or max_changed < 0 or window < 1 or not 0 < residual < 1:
        raise ValueError("Invalid threshold")
    paths = frames(folder)
    rest = load(paths[0])
    h, w = rest.shape[:2]
    keep = None
    if protect:
        with Image.open(protect) as mask:
            if mask.mode not in ("1", "L"):
                raise ValueError("Use a grayscale mask, white over art that must stay visible")
            keep = np.asarray(mask.convert("L")) >= 128
        if keep.shape != (h, w) or not keep.any():
            raise ValueError("Empty mask or canvas mismatch")
    boxes = {}
    for name, box in (eyes or {}).items():
        x, y, r, b = [round(q * s) for q, s in zip(box, (w, h, w, h))]
        if min(r - x, b - y) < 8:
            raise ValueError(f"Region {name} must be at least 8x8 pixels")
        boxes[name] = np.s_[y:b, x:r]
    tiles = {name: [] for name in boxes}
    covered, mixed = [], []
    for path in paths:
        frame = load(path, (w, h))
        for name, box in boxes.items():
            tiles[name].append(frame[box].copy())
        if keep is not None:
            y, x = np.nonzero(keep & (np.abs(frame - rest).max(axis=2) > tolerance))
            if len(x) > max_changed:
                covered.append(dict(frame=path.name, changed_px=len(x), bounds_xyxy=[
                    int(x.min()), int(y.min()), int(x.max() + 1), int(y.max() + 1)]))
    for name, rows in tiles.items():
        for i in range(1, len(rows) - 1):
            found = blend(rows, i, window, tolerance)
            if found and found[0] <= residual:
                mixed.append(dict(frame=paths[i].name, eye=name, residual=round(found[0], 4),
                                  weight=round(found[1], 3),
                                  between=[paths[found[2]].name, paths[found[3]].name]))
    return dict(frames=len(paths), canvas=[w, h], tolerance=tolerance,
                protected_px=int(keep.sum()) if keep is not None else None,
                covered=covered, mixed=mixed, review=bool(covered or mixed),
                visual_review_required=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, help="Numbered PNGs. The first frame has open eyes.")
    parser.add_argument("--protect", type=Path, help="Grayscale mask of hair or props over the eyes")
    parser.add_argument("--eye", type=region, action="append", default=[],
                        metavar="NAME,X0,Y0,X1,Y1", help="Region to check for blended states")
    parser.add_argument("--tolerance", type=int, default=24, help="Channel difference to ignore")
    parser.add_argument("--max-changed", type=int, default=0, help="Allowed pixels per frame")
    parser.add_argument("--fail-on-review", action="store_true")
    args = parser.parse_args()
    if len(dict(args.eye)) != len(args.eye):
        parser.error("Use distinct region names")
    try:
        report = audit(args.folder, args.protect, dict(args.eye), args.tolerance, args.max_changed)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print(json.dumps(report, indent=2))
    if args.fail_on_review and report["review"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
