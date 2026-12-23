"""Check how much clothing and ornaments really move while the model performs.

usage: cloth_audit.py performance.json [--min-px 1.5] [--min-share 0.25] [--fail-on-review]

Record the tracks from the exported model while the physics runs, using input inside the
range of the user's own face tracking. All positions are pixels in the final stream frame.

"still" is the tip in the same frame with every physics output at rest. It takes out leaning and
turning of the whole body, which would otherwise count as swing. Without it the root is used.

{"parts": {"tassel": {"root": [[x, y], ...], "tip": [[x, y], ...], "still": [[x, y], ...], "swings": true},
           "arm":    {"root": [...], "tip": [...], "swings": false}},
 "outputs": {"ParamSkirt": {"range": [-1, 1], "rest": 0, "values": [...]}}}
"""
import argparse
import json
import math
from pathlib import Path


def number(x):
    return type(x) in (int, float) and math.isfinite(x)


def series(rows, name):
    if not isinstance(rows, list) or len(rows) < 8 or not all(
            isinstance(r, list) and len(r) == 2 and all(map(number, r)) for r in rows):
        raise ValueError(name + ": expected at least 8 [x, y] samples")
    return rows


def correlation(a, b):
    ma, mb = sum(a) / len(a), sum(b) / len(b)
    va, vb = sum((x - ma) ** 2 for x in a), sum((x - mb) ** 2 for x in b)
    if va < 1e-9 or vb < 1e-9:
        return 0.
    return sum((x - ma) * (y - mb) for x, y in zip(a, b)) / math.sqrt(va * vb)


def spread(values, low=.02, high=.98):
    """Travel without the rarest extremes, so that one spike does not hide a stiff part."""
    v = sorted(values)
    return v[round((len(v) - 1) * high)] - v[round((len(v) - 1) * low)]


def swing(part):
    """Movement of the tip that the body alone does not explain."""
    base = part.get("still", part["root"])
    return [t[0] - r[0] for r, t in zip(base, part["tip"])], [t[1] - r[1] for r, t in zip(base, part["tip"])]


def audit(data, min_px=1.5, min_share=.25, lockstep=.995, clipped=.02):
    if not isinstance(data, dict) or not isinstance(data.get("parts"), dict) or not data["parts"]:
        raise ValueError("Include at least one part")
    result, review, count = {}, [], None
    for name, part in data["parts"].items():
        for end in ("root", "tip") + (("still",) if "still" in part else ()):
            rows = series(part.get(end), f"{name} {end}")
            if count is not None and len(rows) != count:
                raise ValueError("All tracks need the same number of frames")
            count = len(rows)
        x, y = swing(part)
        travel = math.hypot(spread(x), spread(y))
        result[name] = dict(swing_px=round(travel, 2), root_px=round(math.hypot(spread([r[0] for r in part["root"]]), spread([r[1] for r in part["root"]])), 2))
        if part.get("swings", True) and travel < min_px:
            review.append(f"{name}: does not swing ({travel:.2f} px)")
        if not part.get("swings", True) and travel > min_px:
            review.append(f"{name}: expected to stay rigid ({travel:.2f} px)")
    moving = [n for n, p in data["parts"].items() if p.get("swings", True) and result[n]["swing_px"] >= min_px]
    twins = []
    for i, a in enumerate(moving):
        for b in moving[i + 1:]:
            c = correlation(swing(data["parts"][a])[0], swing(data["parts"][b])[0])
            if abs(c) > lockstep:
                twins.append([a, b, round(c, 4)])
    # Two mirrored sleeves may match. A whole outfit in step is one sheet of cloth.
    pairs = len(moving) * (len(moving) - 1) / 2
    if pairs >= 3 and len(twins) > .5 * pairs:
        review.append("most parts swing in step, as if they were one layer")
    outputs = {}
    for name, o in data.get("outputs", {}).items():
        lo, hi = o["range"]; rest = o.get("rest", 0); v = o["values"]
        if not all(map(number, v)) or not v or hi <= lo:
            raise ValueError(name + ": invalid output samples")
        room = max(hi - rest, rest - lo)
        share = max(abs(x - rest) for x in v) / room
        # Resting at the end of the range, as with a 0 to 1 output, is not a limit.
        edge = sum(x >= hi - 1e-4 and rest < hi or x <= lo + 1e-4 and rest > lo for x in v) / len(v)
        outputs[name] = dict(share=round(share, 3), at_limit=round(edge, 3))
        if share < min_share:
            review.append(f"{name}: physics uses {share:.0%} of the range")
        if edge > clipped:
            review.append(f"{name}: stuck at the limit in {edge:.0%} of the frames")
    return dict(frames=count, parts=result, in_step=twins, outputs=outputs, review=review, review_only=True)


def main(args=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("performance", type=Path)
    p.add_argument("--min-px", type=float, default=1.5)
    p.add_argument("--min-share", type=float, default=.25)
    p.add_argument("--fail-on-review", action="store_true")
    a = p.parse_args(args)
    try:
        report = audit(json.loads(a.performance.read_text(encoding="utf-8-sig")), a.min_px, a.min_share)
    except (OSError, ValueError, KeyError, TypeError) as e:
        print(f"error: {e}")
        return 2
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return int(a.fail_on_review and bool(report["review"]))


if __name__ == "__main__":
    raise SystemExit(main())
