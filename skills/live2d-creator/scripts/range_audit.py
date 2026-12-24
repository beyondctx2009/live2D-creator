"""Find parts that vanish at the end of a parameter, and parts that swap places while it moves.

usage: range_audit.py MODEL_FOLDER --core LIBRARY [--ignore PARAM ...] [--poses 1500] [--fail-on-review]

Cubism Core hides a part as soon as one of its parameters leaves the keys of that part, and it
cuts blended draw orders down to whole numbers, so 806 can come out as 805 between two keys.
Both look fine at the keys and in the default pose. This script moves every parameter of the
exported .moc3 through its whole range and reports
  vanishing  parameter, the range in which everything stays visible, the parts that are lost
  slipping   parts whose draw order drops by exactly one, and whether that changes the picture
A part that fades out before it is gone is not reported. An outfit or prop that is switched off
in one step is, so read the names or pass its switch with --ignore.

LIBRARY is the Live2D Cubism Core of your own installation or SDK, such as
Live2DCubismCore.dll in "VTube Studio_Data/Plugins/x86_64". It is not included here.
Requires NumPy.
"""
import argparse
import ctypes as C
import json
from pathlib import Path

import numpy as np


class Core:
    """The few functions of Cubism Core that are needed to pose a model."""

    def __init__(self, library, moc):
        self.lib = lib = C.CDLL(str(library))
        self.keep = []
        for name in ("csmReviveMocInPlace", "csmInitializeModelInPlace"):
            getattr(lib, name).restype = C.c_void_p
        lib.csmGetSizeofModel.restype = C.c_uint
        data = Path(moc).read_bytes()
        place = self.room(len(data), 64)
        C.memmove(place, data, len(data))
        revived = lib.csmReviveMocInPlace(C.c_void_p(place), len(data))
        if not revived:
            raise ValueError("Cubism Core cannot read this .moc3. Is the library older than the model?")
        size = lib.csmGetSizeofModel(C.c_void_p(revived))
        self.model = C.c_void_p(lib.csmInitializeModelInPlace(C.c_void_p(revived), C.c_void_p(self.room(size, 16)), size))
        n, self.count = lib.csmGetParameterCount(self.model), lib.csmGetDrawableCount(self.model)
        self.parameters = [s.decode() for s in self.pointer("csmGetParameterIds", C.c_char_p)[:n]]
        self.parts = [s.decode() for s in self.pointer("csmGetDrawableIds", C.c_char_p)[:self.count]]
        self.values = self.array("csmGetParameterValues", C.c_float, n)
        self.low, self.high, self.default = (self.array(f"csmGetParameter{t}Values", C.c_float, n).astype(float)
                                             for t in ("Minimum", "Maximum", "Default"))

    def room(self, size, align):
        block = C.create_string_buffer(size + align)
        self.keep.append(block)
        return (C.addressof(block) + align - 1) // align * align

    def pointer(self, name, kind):
        call = getattr(self.lib, name)
        call.restype = C.c_void_p
        return C.cast(call(self.model), C.POINTER(kind))

    def array(self, name, kind, count):
        return np.ctypeslib.as_array(self.pointer(name, kind), (count,))

    def pose(self, values):
        """Returns opacity (0 when hidden), whole draw order and render order of every part."""
        self.values[:] = values
        self.lib.csmUpdateModel(self.model)
        shown = (self.array("csmGetDrawableDynamicFlags", C.c_ubyte, self.count) & 1) > 0
        return (np.where(shown, self.array("csmGetDrawableOpacities", C.c_float, self.count), 0),
                self.array("csmGetDrawableDrawOrders", C.c_int, self.count).copy(),
                self.array("csmGetDrawableRenderOrders", C.c_int, self.count).copy())


def cliffs(core, index, end, usual, lost, steps=24):
    """Parts that are cut off instead of faded out on the way to `end`, each with its last visible value.

    Core snaps to a key within about .001, so even a clean but narrow fade ends in a small step.
    Only parts that still had half of their usual opacity count as cut off.
    """
    found, left = {}, lost.copy()
    while left.any():
        good, bad = core.default[index], end
        for _ in range(steps):
            middle = (good + bad) / 2
            values = core.default.copy()
            values[index] = middle
            if (core.pose(values)[0][left] > 0).all():
                good = middle
            else:
                bad = middle
        values = core.default.copy()
        values[index] = bad
        gone = left & (core.pose(values)[0] == 0)
        values[index] = good
        before = core.pose(values)[0]
        if not gone.any():  # the end itself is the only value at which they are missing
            gone = left.copy()
        found.update({k: float(good) for k in np.nonzero(gone & (before > usual / 2))[0]})
        left &= ~gone
    return found


def audit(core, ignore=(), poses=1500, seed=0):
    unknown = set(ignore) - set(core.parameters)
    if unknown:
        raise ValueError(f"No such parameter: {', '.join(sorted(unknown))}")
    free = [i for i, name in enumerate(core.parameters) if name not in ignore]
    opacity, order, stack = core.pose(core.default)
    shown, meant = opacity > 0, np.zeros(core.count, bool)
    vanishing, safe_low, safe_high = [], core.low.copy(), core.high.copy()
    for i in free:
        row = dict(parameter=core.parameters[i], limits=[float(core.low[i]), float(core.high[i])])
        kept, missing = list(row["limits"]), set()
        for side, end in enumerate(row["limits"]):
            values = core.default.copy()
            values[i] = end
            seen, now, _ = core.pose(values)
            meant |= now != order  # a part that changes its place at a key does so on purpose
            cut = cliffs(core, i, end, opacity, shown & (seen == 0))
            if cut:
                kept[side] = round((min if side else max)(cut.values()), 2)
                missing |= {core.parts[k] for k in cut}
        if missing:
            vanishing.append(dict(row, all_visible=kept, parts=sorted(missing)))
            safe_low[i], safe_high[i] = kept
    # Draw orders only slip between keys, so whole random poses are needed. Stay where all parts show.
    rng = np.random.default_rng(seed)
    slipped, changed = np.zeros(core.count, int), np.zeros(core.count, int)
    for _ in range(poses):
        values = core.default.copy()
        move = [i for i in free if rng.random() < .7]
        values[move] = rng.uniform(safe_low[move], safe_high[move])
        seen, now, render = core.pose(values)
        seen = seen > 0
        down = seen & shown & ~meant & (now == order - 1)
        slipped += down
        if down.any():
            both = np.nonzero(seen & shown)[0]
            # A slip only matters if the part ends up on the other side of another one.
            for k in np.nonzero(down)[0]:
                changed[k] += bool(((render[both] < render[k]) != (stack[both] < stack[k])).any())
    slipping = [dict(part=core.parts[k], poses=int(slipped[k]), reordered=int(changed[k]))
                for k in np.argsort(-changed, kind="stable") if slipped[k]]
    review = [f"{v['parameter']}: {len(v['parts'])} parts vanish outside {v['all_visible'][0]:g} to {v['all_visible'][1]:g}"
              for v in vanishing]
    if any(s["reordered"] for s in slipping):
        review.append(f"{sum(s['reordered'] > 0 for s in slipping)} parts change places because their draw order is rounded down")
    return dict(parameters=len(core.parameters), parts=core.count, poses=poses, vanishing=vanishing, slipping=slipping, review=review)


def main(args=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("model", type=Path, help="Folder with one .moc3, or the .moc3 itself")
    parser.add_argument("--core", type=Path, required=True, help="Live2D Cubism Core library of your installation")
    parser.add_argument("--ignore", nargs="+", default=[], metavar="PARAM", help="Switches that hide parts on purpose")
    parser.add_argument("--poses", type=int, default=1500)
    parser.add_argument("--fail-on-review", action="store_true")
    args = parser.parse_args(args)
    try:
        mocs = [args.model] if args.model.is_file() else sorted(args.model.glob("*.moc3"))
        if len(mocs) != 1:
            raise ValueError(f"Expected one .moc3 in {args.model}, found {len(mocs)}")
        if args.poses < 1:
            raise ValueError("--poses must be positive")
        report = audit(Core(args.core.resolve(strict=True), mocs[0]), args.ignore, args.poses)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print(json.dumps(dict(review_only=True, **report), indent=2))
    if args.fail_on_review and report["review"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
