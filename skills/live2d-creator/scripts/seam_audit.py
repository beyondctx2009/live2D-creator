"""Rank suspicious regions in numbered PNG renders for visual review."""
import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image


def region(spec):
    name, *coords = spec.split(",")
    x, y, right, bottom = map(float, coords)
    if not name or not (0 <= x < right <= 1 and 0 <= y < bottom <= 1):
        raise ValueError("Expected name,x0,y0,x1,y1 within [0,1]")
    return name, (x, y, right, bottom)


def longest(rows):
    """Longest True run without crossing a row boundary."""
    change = np.diff(np.pad(rows, ((0, 0), (1, 1))).astype(np.int8), axis=1)
    y, start = np.nonzero(change == 1)
    if not len(y):
        return 0, 0, 0
    lengths = np.nonzero(change == -1)[1] - start
    i = lengths.argmax()
    return int(lengths[i]), int(start[i]), int(y[i])


def measure(tile, prev, contrast=24):
    rgb, alpha = tile[:, :, :3], tile[:, :, 3]
    solid = alpha >= 240
    edge = (0, None, None, None)
    gaps = np.zeros_like(solid)
    for axis in (0, 1):
        # Only compare fully covered neighbours. A transparent silhouette
        # is not an opaque colour step.
        pixels = np.moveaxis(rgb, axis, 0)
        mask = np.moveaxis(solid, axis, 0)
        delta = np.abs(np.diff(pixels, axis=0)).max(axis=2)
        length, start, row = longest((delta >= contrast) & mask[1:] & mask[:-1])
        if length > edge[0]:
            edge = ((length, "horizontal", start, row + 1) if axis == 0
                    else (length, "vertical", row + 1, start))
        covered = np.maximum.accumulate(mask, axis=0)
        covered &= np.maximum.accumulate(mask[::-1], axis=0)[::-1]
        gaps |= np.moveaxis(covered, 0, axis) & (alpha < 128)
    # Premultiplication ignores hidden RGB on fully transparent pixels.
    visible = tile.astype(np.float32)
    visible[:, :, :3] *= visible[:, :, 3:] / 255
    jump = None if prev is None else round(float(np.abs(visible - prev).mean()), 3)
    return edge, int(gaps.sum()), jump, visible


def audit(folder, regions, contrast=24):
    paths = sorted((p for p in folder.glob("*.png") if p.stem.isdecimal()),
                   key=lambda p: (int(p.stem), p.name))
    if not paths:
        raise ValueError("Need numbered PNGs such as 0.png, 1.png")
    previous = {}
    last = size = None
    results = []
    for path in paths:
        index = int(path.stem)
        if last is not None and index != last + 1:
            raise ValueError(f"Missing or duplicate frame before {path.name}")
        last = index
        with Image.open(path) as im:
            if size and im.size != size:
                raise ValueError(f"Canvas changed at {path.name}")
            size = w, h = im.size
            rgba = np.asarray(im.convert("RGBA"))
        alpha_available = bool(rgba[:, :, 3].min() < 255)
        for name, box in regions.items():
            x, y, r, b = [round(q * scale) for q, scale in zip(box, (w, h, w, h))]
            if min(r - x, b - y) < 2:
                raise ValueError(f"Region {name} must be at least 2x2 pixels")
            tile = rgba[y:b, x:r].astype(np.int16)
            edge, gaps, jump, previous[name] = measure(tile, previous.get(name), contrast)
            length, direction, u, v = edge
            results.append(dict(frame=path.name, region=name,
                                gap_pixels=gaps if alpha_available else None,
                                step_px=length, direction=direction,
                                start=[x + u, y + v] if length else None,
                                change=jump))
    return dict(frames=len(paths), canvas=size, contrast=contrast, regions=regions,
                review_only=True, samples=results)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--region", type=region, action="append", required=True,
                        metavar="NAME,X0,Y0,X1,Y1")
    parser.add_argument("--contrast", type=int, default=24)
    args = parser.parse_args()
    if len(dict(args.region)) != len(args.region) or not 1 <= args.contrast <= 255:
        parser.error("Use distinct names and contrast in [1,255]")
    try:
        report = audit(args.folder, dict(args.region), args.contrast)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    for metric in ("step_px", "gap_pixels", "change"):
        rows = [r for r in report["samples"] if r[metric]]
        report[metric + "_top"] = sorted(rows, key=lambda r: -r[metric])[:10]
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
