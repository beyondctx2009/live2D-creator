"""Review tracked seams, signed overlap and comparison inset magnification."""
import argparse
import json
import math
from pathlib import Path


def number(value):
    return type(value) in (int, float) and math.isfinite(value)


def track(spec):
    mode = spec.get("mode")
    if mode not in ("join", "cover"):
        raise ValueError("Expected join or cover")
    limit = spec.get("limit_px")
    if not number(limit) or limit < 0:
        raise ValueError("Expected a non-negative limit_px")
    rows = spec.get("samples")
    if not isinstance(rows, list) or not rows:
        raise ValueError("Missing samples")
    values = []
    flagged = []
    last = None
    for row in rows:
        if not isinstance(row, list) or len(row) != (5 if mode == "join" else 7):
            raise ValueError(f"Wrong sample width for {mode}")
        frame, ax, ay, bx, by, *normal = row
        if type(frame) is not int or frame < 0 or (last is not None and frame != last + 1):
            raise ValueError("Expected consecutive integer frames")
        if not all(map(number, row[1:])):
            raise ValueError(f"Invalid coordinate at frame {frame}")
        last = frame
        if mode == "join":
            value = math.hypot(ax - bx, ay - by)
            suspect = value > limit
        else:
            nx, ny = normal
            length = math.hypot(nx, ny)
            if length == 0:
                raise ValueError(f"Missing edge direction at frame {frame}")
            value = ((ax - bx) * nx + (ay - by) * ny) / length
            suspect = value < limit
        if not math.isfinite(value):
            raise ValueError(f"Invalid measurement at frame {frame}")
        values.append((value, frame))
        if suspect:
            flagged.append(frame)
    worst = max if mode == "join" else min
    value, frame = worst(values, key=lambda item: item[0])
    return dict(mode=mode, limit_px=limit, worst_px=round(value, 4),
                worst_frame=frame, flagged_frames=flagged, frames=len(rows))


def inset(spec):
    # Widths are measured before any uniform resize of the finished composition.
    dims = [spec.get(k) for k in ("source_width", "panel_width", "crop_width", "inset_width")]
    minimum = spec.get("min_zoom", 2)
    if not all(number(x) and x > 0 for x in dims) or not number(minimum) or minimum <= 0:
        raise ValueError("Expected positive widths and min_zoom")
    source, panel, crop, display = dims
    if crop > source:
        raise ValueError("Crop exceeds source width")
    zoom = (display / crop) / (panel / source)
    if not math.isfinite(zoom):
        raise ValueError("Invalid inset scale")
    return dict(zoom=round(zoom, 4), min_zoom=minimum, below_minimum=zoom < minimum)


def audit(data):
    if not isinstance(data, dict) or not data or set(data) - {"tracks", "insets"}:
        raise ValueError("Expected tracks or insets")
    report = {"review_only": True}
    review = []
    for key, analyze in (("tracks", track), ("insets", inset)):
        specs = data.get(key, {})
        if not isinstance(specs, dict):
            raise ValueError(f"Expected named {key}")
        report[key] = {}
        for name, spec in specs.items():
            if not name.strip() or not isinstance(spec, dict):
                raise ValueError(f"Invalid entry in {key}")
            try:
                result = analyze(spec)
            except ValueError as exc:
                raise ValueError(f"{key}/{name}: {exc}") from exc
            report[key][name] = result
            if result.get("flagged_frames") or result.get("below_minimum"):
                review.append(f"{key}/{name}")
    if not report["tracks"] and not report["insets"]:
        raise ValueError("No measurements supplied")
    report["review"] = review
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("measurements", type=Path)
    parser.add_argument("--fail-on-review", action="store_true",
                        help="Exit 1 if a supplied threshold is crossed")
    args = parser.parse_args()
    try:
        report = audit(json.loads(args.measurements.read_text(encoding="utf-8-sig")))
    except (OSError, ValueError, OverflowError, ZeroDivisionError) as exc:
        parser.error(str(exc))
    print(json.dumps(report, indent=2))
    if args.fail_on_review and report["review"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
