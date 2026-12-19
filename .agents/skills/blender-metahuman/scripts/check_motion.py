"""Check sampled poses for missing data, angular jumps and grip drift."""

import argparse
import csv
import math


def read_samples(path):
    joints = {}
    with open(path, newline="", encoding="utf-8-sig") as stream:
        for row in csv.DictReader(stream):
            joint, frame = row["joint"].strip(), int(row["frame"])
            samples = joints.setdefault(joint, {})
            values = [float(row[k]) for k in "x y z qw qx qy qz".split()]
            norm = math.hypot(*values[3:])
            if not joint or frame in samples or not norm or not all(map(math.isfinite, values + [norm])):
                raise ValueError(f"invalid or duplicate pose {joint} at {frame}")
            samples[frame] = values[:3], [v / norm for v in values[3:]]
    if not joints:
        raise ValueError("empty take")
    return joints


def check(joints, limit, contacts):
    first = min(min(samples) for samples in joints.values())
    last = max(max(samples) for samples in joints.values())
    for joint, samples in joints.items():
        if min(samples) != first or max(samples) != last:
            yield f"{joint} incomplete coverage of {first}..{last}"
        frames = sorted(samples)
        for a, b in zip(frames, frames[1:]):
            if b != a + 1:
                yield f"{joint} gap {a}..{b}"
                continue
            dot = sum(x * y for x, y in zip(samples[a][1], samples[b][1]))
            angle = math.degrees(2 * math.acos(min(1, abs(dot))))
            if angle > limit and not math.isclose(angle, limit, abs_tol=1e-6):
                yield f"{joint} frame {b} step {angle:.3f} degrees"
    for joint, start, end, tolerance in contacts:
        start, end, tolerance = int(start), int(end), float(tolerance)
        samples = joints[joint]
        if end <= start or not math.isfinite(tolerance) or tolerance < 0:
            raise ValueError("invalid contact window or tolerance")
        origin = samples[start][0]
        drift, frame = max((math.dist(origin, samples[i][0]), i) for i in range(start, end + 1))
        if drift > tolerance and not math.isclose(drift, tolerance, abs_tol=1e-9):
            yield f"{joint} frame {frame} drift {drift:.6f} m"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv")
    parser.add_argument("--max-degrees", required=True, type=float)
    parser.add_argument("--contact", nargs=4, action="append", default=[],
                        metavar=("JOINT", "FIRST", "LAST", "METERS"))
    args = parser.parse_args()
    if not 0 < args.max_degrees <= 180:
        parser.error("expected a step limit in (0,180]")
    try:
        joints = read_samples(args.csv)
        issues = list(check(joints, args.max_degrees, args.contact))
    except (KeyError, ValueError, TypeError, AttributeError, OSError, csv.Error) as exc:
        parser.error(f"missing or invalid input: {exc}")
    for issue in issues:
        print(issue)
    print(f"{len(joints)} tracks, {len(issues)} flags")
    return int(bool(issues))


if __name__ == "__main__":
    raise SystemExit(main())
