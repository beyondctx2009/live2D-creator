"""Compare measured eye widths and facial landmarks during an isolated yaw sweep."""
import argparse
import json
import math
from pathlib import Path


FIELDS = ("yaw", "eye_l", "eye_r", "nose", "mouth", "chin")
LIMITS = ("eye_growth_pct", "eye_loss_pct", "return_px", "min_chin_span_px")


def finite(value):
    return type(value) in (int, float) and math.isfinite(value)


def audit(data):
    if not isinstance(data, dict) or set(data) - {"samples", "limits"}:
        raise ValueError("Expected samples and optional limits")
    limits = data.get("limits", {})
    if not isinstance(limits, dict) or set(limits) - set(LIMITS):
        raise ValueError("Unknown limit")
    if any(not finite(x) or x < 0 for x in limits.values()):
        raise ValueError("Limits must be finite and nonnegative")
    rows = data.get("samples")
    if not isinstance(rows, list) or len(rows) < 4:
        raise ValueError("Supply neutral, turns in both directions and a final neutral")
    for i, row in enumerate(rows):
        if not isinstance(row, list) or len(row) != len(FIELDS) or not all(map(finite, row)):
            raise ValueError(f"Invalid sample {i}, expected {FIELDS}")
        if min(row[1:3]) <= 0:
            raise ValueError(f"Measure open eyes at sample {i}")
    yaw = [r[0] for r in rows]
    if yaw[0] != 0 or yaw[-1] != 0 or not min(yaw) < 0 < max(yaw):
        raise ValueError("Use yaw relative to neutral, cover both signs and return to zero")

    base = rows[0]
    samples = []
    review = []

    def flag(i, key, part):
        review.append(dict(sample=i, yaw=yaw[i], reason=key, part=part))

    for i, row in enumerate(rows):
        change = [v - b for v, b in zip(row[1:], base[1:])]
        growth = [100 * (row[k] / base[k] - 1) for k in (1, 2)]
        if not all(map(finite, change + growth)):
            raise ValueError(f"Measurement overflow at sample {i}")
        for k, pct in enumerate(growth, 1):
            for key, value in (("eye_growth_pct", pct), ("eye_loss_pct", -pct)):
                if key in limits and value > limits[key] + 1e-9:
                    flag(i, key, FIELDS[k])
        if row[0] == 0 and "return_px" in limits:
            for k, delta in enumerate(change, 1):
                if abs(delta) > limits["return_px"]:
                    flag(i, "return_px", FIELDS[k])
        samples.append(dict(yaw=row[0], eye_l_pct=round(growth[0], 4),
                            eye_r_pct=round(growth[1], 4), nose_dx=change[2],
                            mouth_dx=change[3], chin_dx=change[4]))
    a, b = yaw.index(min(yaw)), yaw.index(max(yaw))
    span = abs(rows[b][5] - rows[a][5])
    if not finite(span):
        raise ValueError("Invalid chin span")
    if span < limits.get("min_chin_span_px", 0):
        flag(a, "min_chin_span_px", "chin")
        flag(b, "min_chin_span_px", "chin")
    return dict(review_only=True, limits=limits, samples=samples, extremes=[a, b],
                chin_span_px=span, review=review)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("measurements", type=Path)
    parser.add_argument("--fail-on-review", action="store_true")
    args = parser.parse_args()
    try:
        data = json.loads(args.measurements.read_text(encoding="utf-8-sig"))
        report = audit(data)
    except (OSError, ValueError, OverflowError) as exc:
        parser.error(str(exc))
    print(json.dumps(report, indent=2, allow_nan=False))
    if args.fail_on_review and report["review"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
