from seaborn._base import infer_orient
from seaborn.category_axes import categorical_axis_levels, category_positions
from seaborn.category_contrasts import value_extents
from seaborn.category_spreads import rescale_within_levels


def flag_extremes(x=None, y=None, orient=None, order=None):
    axis = infer_orient(x, y, orient, require_numeric=True)
    scaled = rescale_within_levels(x, y, axis, order)
    positions = category_positions(x, y, axis, order)
    extents = value_extents(x, y, axis, order)
    flags = []
    for pos, s in zip(positions, scaled):
        if s is None:
            flags.append(None)
            continue
        _, lo, hi = extents[pos]
        if hi - lo == 0:
            # rescale_within_levels reports 0.0 for zero-width levels
            flags.append("flat")
        elif s == 0.0:
            flags.append("low")
        elif s == 1.0:
            flags.append("high")
        else:
            flags.append("inner")
    return flags


def count_extremes(x=None, y=None, orient=None, order=None):
    axis = infer_orient(x, y, orient, require_numeric=True)
    _, levels = categorical_axis_levels(x, y, axis, order)
    positions = category_positions(x, y, axis, order)
    flags = flag_extremes(x, y, axis, order)
    lows = [0] * len(levels)
    highs = [0] * len(levels)
    for pos, flag in zip(positions, flags):
        if flag == "low":
            lows[pos] += 1
        elif flag == "high":
            highs[pos] += 1
    return [(level, lo, hi) for level, lo, hi in zip(levels, lows, highs)]


def extreme_rows(x=None, y=None, orient=None, order=None, side="both"):
    wanted = {"low": ("low",), "high": ("high",), "both": ("low", "high")}
    if side not in wanted:
        raise ValueError(f"Unknown side {side!r}")
    axis = infer_orient(x, y, orient, require_numeric=True)
    _, levels = categorical_axis_levels(x, y, axis, order)
    positions = category_positions(x, y, axis, order)
    flags = flag_extremes(x, y, axis, order)
    keyed = []
    for i, (pos, flag) in enumerate(zip(positions, flags)):
        if flag in wanted[side]:
            keyed.append((pos, i))
    keyed.sort()
    return [(levels[pos], i) for pos, i in keyed]
