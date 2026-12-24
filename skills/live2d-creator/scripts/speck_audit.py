"""Find specks and torn edges that a new version shows while it moves and the old one does not.

usage: speck_audit.py old_folder new_folder [--grow 3] [--sheet marks.png]

Render the same numbered poses from both versions in the same framing. The first picture is
the rest pose, the others push the swinging parts to both ends and turn the head. Small dark
or bright marks that the old picture lacks nearby are counted. Marks at rest can be detail
that was put back on purpose. Marks that only appear in the other poses are pieces of a part
in front that stayed on the part behind it.
Requires Pillow, NumPy and SciPy. The count only says where to look: open the sheet.
"""
import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as nd


def marks(old, new, size=9, contrast=30, near=9, least=3):
    """Mask of marks narrower than size px that are new, and their number."""
    if old.shape != new.shape:
        raise ValueError("The two pictures differ in size")
    found = np.zeros(old.shape, bool)
    for sign in (1, -1):
        a, b = (sign * v.astype(float) for v in (old, new))
        had = nd.grey_closing(a, (size, size)) - a
        has = nd.grey_closing(b, (size, size)) - b
        found |= (has > contrast) & (nd.grey_dilation(had, (near, near)) < .45 * has)
    lab, n = nd.label(found, np.ones((3, 3)))
    keep = np.r_[False, nd.sum(found, lab, range(1, n + 1)) >= least] if n else np.zeros(1, bool)
    return keep[lab], int(keep.sum())


def worst(mask, window=41, count=5):
    """Centres of the most crowded places."""
    w = nd.uniform_filter(mask.astype(float), window) * window * window
    spots = []
    for _ in range(count):
        y, x = np.unravel_index(w.argmax(), w.shape)
        if w[y, x] < 8:
            break
        spots.append(dict(x=int(x), y=int(y), px=int(round(w[y, x]))))
        w[max(0, y - window):y + window, max(0, x - window):x + window] = 0
    return spots


def audit(old, new, grow=3):
    """grow: marks a pose may have beyond those of the rest pose."""
    if not old or len(old) != len(new):
        raise ValueError("Both folders need the same poses")
    masks, poses = [], []
    for i, (a, b) in enumerate(zip(old, new)):
        m, n = marks(a, b)
        masks.append(m)
        poses.append(dict(pose=i, marks=n, px=int(m.sum()), worst=worst(m)))
    rest = poses[0]["marks"]
    review = [f"pose {p['pose']}: {p['marks']} marks, {rest} at rest" for p in poses[1:] if p["marks"] > rest + grow]
    return dict(review_only=True, rest_marks=rest, poses=poses, review=review), masks


def sheet(old, new, poses, path, half=60, cell=320, rows=8):
    """Old and new picture side by side at the worst places."""
    spots = sorted(((s["px"], p["pose"], s["x"], s["y"]) for p in poses for s in p["worst"]), reverse=True)[:rows]
    out = Image.new("RGB", (2 * cell, max(1, len(spots)) * cell))
    for r, (_, i, x, y) in enumerate(spots):
        for c, path_ in enumerate((old[i], new[i])):
            out.paste(Image.open(path_).convert("RGB").crop((x - half, y - half, x + half, y + half)).resize((cell, cell)),
                      (c * cell, r * cell))
    out.save(path)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("old")
    p.add_argument("new")
    p.add_argument("--grow", type=int, default=3, help="Marks a pose may have beyond the rest pose")
    p.add_argument("--sheet", help="Save close-ups of the worst places, old left and new right")
    p.add_argument("--fail-on-review", action="store_true")
    a = p.parse_args()
    files = [sorted(Path(f).glob("*.png")) for f in (a.old, a.new)]
    if [f.name for f in files[0]] != [f.name for f in files[1]]:
        p.error("Both folders need the same file names")
    grey = [[np.asarray(Image.open(f).convert("L")) for f in fs] for fs in files]
    report, _ = audit(*grey, grow=a.grow)
    if a.sheet:
        sheet(*files, report["poses"], a.sheet)
    print(json.dumps(report, indent=2))
    if a.fail_on_review and report["review"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
