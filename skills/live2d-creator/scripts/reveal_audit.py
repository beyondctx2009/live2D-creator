"""Check required reveal masks against isolated backing layers before rigging."""
import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image


def audit(backing, masks, minimum=245):
    if not 1 <= minimum <= 255 or not masks:
        raise ValueError("Need at least one mask and an alpha threshold of 1..255")
    with Image.open(backing) as image:
        if "A" not in image.getbands():
            raise ValueError("Export the isolated backing with alpha")
        alpha = np.asarray(image.getchannel("A"))
    rows = []
    for path in masks:
        with Image.open(path) as mask:
            if mask.mode not in ("1", "L"):
                raise ValueError(f"{path}: use a grayscale reveal mask, white inside")
            required = np.asarray(mask.convert("L")) >= 128
        if required.shape != alpha.shape or not required.any():
            raise ValueError(f"{path}: empty mask or canvas mismatch")
        y, x = np.nonzero(required & (alpha < minimum))
        box = [int(x.min()), int(y.min()), int(x.max()+1), int(y.max()+1)] if x.size else None
        rows.append(dict(mask=Path(path).name, required=int(required.sum()),
                         missing=int(x.size), bounds_xyxy=box))
    return dict(backing=Path(backing).name, minimum_alpha=minimum, checks=rows,
                coverage_ok=all(row["missing"] == 0 for row in rows),
                visual_review_required=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("backing", type=Path)
    parser.add_argument("masks", type=Path, nargs="+")
    parser.add_argument("--min-alpha", type=int, default=245)
    args = parser.parse_args()
    try:
        result = audit(args.backing, args.masks, args.min_alpha)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["coverage_ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
