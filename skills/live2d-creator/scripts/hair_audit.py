"""Review isolated head follow and secondary hair motion in screen pixels."""
import argparse
import json
import math
from pathlib import Path


def valid(x):
    return type(x) in (int, float) and math.isfinite(x)


def p90(values):
    values = sorted(values)
    pos = (len(values) - 1) * .9
    i = int(pos)
    return values[i] + (pos - i) * (values[math.ceil(pos)] - values[i])


def measure(samples):
    """Each row tracks one point across rest, head-only and output-only poses."""
    if not isinstance(samples, list) or not samples:
        raise ValueError("Need a nonempty list of points or a pair of P90 values")
    if len(samples) == 2 and all(valid(x) and x >= 0 for x in samples):
        return samples
    for row in samples:
        if not isinstance(row, list) or len(row) != 6 or not all(map(valid, row)):
            raise ValueError("Expected [restX, restY, headX, headY, outputX, outputY]")
    result = [p90(math.dist(row[:2], row[i:i+2]) for row in samples) for i in (2, 4)]
    if not all(map(valid, result)):
        raise ValueError("Non-finite displacement")
    return result


def audit(data, follow=("root",), swing=("end",), epsilon=.5, collar_limit=None,
          min_follow=.05):
    if not isinstance(data, dict) or "face" not in data:
        raise ValueError("Include a face reference")
    if not valid(epsilon) or epsilon < 0 or (collar_limit is not None and
                                           (not valid(collar_limit) or collar_limit < 0)):
        raise ValueError("Invalid pixel tolerance")
    if not valid(min_follow) or not 0 <= min_follow <= 1:
        raise ValueError("Expected a follow ratio between 0 and 1")
    required = set(follow) | set(swing)
    if not required or required.intersection({"face", "collar"}):
        raise ValueError("Select hair regions separately from face and collar")
    if collar_limit is not None:
        required.add("collar")
    missing = required.difference(data)
    if missing:
        raise ValueError("Missing regions: " + ", ".join(sorted(missing)))
    values = {key: measure(rows) for key, rows in data.items()}
    review = []
    ratios = {}
    face = values["face"][0]
    if face <= epsilon:
        review.append("face: no measurable head turn")
    else:
        for key in dict.fromkeys(follow):
            turn, output = values[key]
            if turn <= epsilon:
                review.append(key + (": output only" if output > epsilon else ": no head follow"))
            elif turn < min_follow * face:
                review.append(key + ": weak head follow")
            ratios[key] = round(turn / face, 4)
    for key in dict.fromkeys(swing):
        if values[key][1] <= epsilon:
            review.append(key + ": no secondary response")
    if collar_limit is not None and values["collar"][0] > collar_limit:
        review.append("collar: moved with the head")
    return dict(review_only=True, epsilon_px=epsilon, collar_limit_px=collar_limit,
                min_follow_ratio=min_follow, follow_ratio=ratios,
                follow=list(follow), swing=list(swing), review=review,
                p90_px={k: dict(head=round(v[0], 4), output=round(v[1], 4))
                        for k, v in values.items()})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("poses", type=Path)
    parser.add_argument("--follow", nargs="+", default=["root"], metavar="REGION")
    parser.add_argument("--swing", nargs="*", default=["end"], metavar="REGION")
    parser.add_argument("--epsilon", type=float, default=.5, help="Noise floor in output pixels")
    parser.add_argument("--collar-limit", type=float, help="Max collar displacement in pixels")
    parser.add_argument("--min-follow", type=float, default=.05, metavar="RATIO",
                        help="Least hair movement as a share of the face movement")
    parser.add_argument("--fail-on-review", action="store_true")
    args = parser.parse_args()
    try:
        data = json.loads(args.poses.read_text(encoding="utf-8-sig"))
        report = audit(data, args.follow, args.swing, args.epsilon, args.collar_limit,
                       args.min_follow)
    except (OSError, ValueError, OverflowError) as exc:
        parser.error(str(exc))
    print(json.dumps(report, indent=2))
    if args.fail_on_review and report["review"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
