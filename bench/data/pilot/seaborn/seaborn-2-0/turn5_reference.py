from seaborn._base import infer_orient
from seaborn.category_axes import categorical_axis_levels, category_positions
from seaborn.category_outliers import count_extremes, extreme_rows, flag_extremes


def extreme_shares(x=None, y=None, orient=None, order=None, side="both"):
    # extreme_rows validates `side` before touching the data
    rows = extreme_rows(x, y, orient, order, side)
    axis = infer_orient(x, y, orient, require_numeric=True)
    _, levels = categorical_axis_levels(x, y, axis, order)
    positions = category_positions(x, y, axis, order)
    flags = flag_extremes(x, y, axis, order)
    totals = [0] * len(levels)
    for pos, flag in zip(positions, flags):
        # None flags mean no rescaled position; 'flat' rows still count
        if flag is not None:
            totals[pos] += 1
    hits = [0] * len(levels)
    lookup = {level: i for i, level in enumerate(levels)}
    for level, _ in rows:
        hits[lookup[level]] += 1
    return [
        (level, round(hit / total, 3) if total else None)
        for level, hit, total in zip(levels, hits, totals)
    ]


def crowded_tails(x=None, y=None, orient=None, order=None, min_count=2):
    if min_count < 1:
        raise ValueError(f"min_count must be at least 1, got {min_count!r}")
    crowded = []
    for level, n_low, n_high in count_extremes(x, y, orient, order):
        for side, n in (("low", n_low), ("high", n_high)):
            if n >= min_count:
                crowded.append((level, side, int(n)))
    return crowded


def extreme_label_map(x=None, y=None, orient=None, order=None, side="both"):
    rows = extreme_rows(x, y, orient, order, side)
    axis = infer_orient(x, y, orient, require_numeric=True)
    _, levels = categorical_axis_levels(x, y, axis, order)
    grouped = {level: [] for level in levels}
    for level, i in rows:
        grouped[level].append(i)
    for level in grouped:
        grouped[level].sort()
    return grouped
