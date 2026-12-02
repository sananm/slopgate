import numpy as np
import pandas as pd
from numbers import Number

from seaborn._base import infer_orient
from seaborn.category_axes import (
    categorical_axis_levels,
    category_positions,
    category_summary,
)


def tally_levels(x=None, y=None, order=None, stat="count"):
    if x is not None and y is not None:
        raise TypeError("Cannot pass values for both `x` and `y`.")
    if stat not in ("count", "percent", "probability", "proportion"):
        raise ValueError(f"Unknown stat {stat!r}")
    if x is None and y is None:
        return []
    axis, vector = ("x", x) if x is not None else ("y", y)
    # Like countplot, add a constant partner vector so that the passed vector
    # ends up on the categorical axis (a single vector would otherwise be
    # treated as the dependent variable).
    dummy = [1] * len(pd.Series(vector))
    pair = (vector, dummy) if axis == "x" else (dummy, vector)
    _, levels = categorical_axis_levels(*pair, axis, order)
    positions = category_positions(*pair, axis, order)
    counts = [0] * len(levels)
    for pos in positions:
        if pos is not None:
            counts[pos] += 1
    if stat == "count":
        return list(zip(levels, counts))
    total = sum(counts)
    scale = 100 if stat == "percent" else 1
    return [
        (level, round(c / total * scale, 3) if total else 0.0)
        for level, c in zip(levels, counts)
    ]


def mean_contrasts(x=None, y=None, orient=None, order=None, reference=None):
    summary = category_summary(x, y, orient, order)
    if not summary:
        return []
    labels = [level for level, _, _ in summary]
    if reference is None:
        ref_label = labels[0]
    else:
        ref_label = str(reference)
        if ref_label not in labels and isinstance(reference, Number):
            ref_label = str(float(reference))
        if ref_label not in labels:
            raise ValueError(f"Reference {reference!r} is not a category level.")
    ref_mean = summary[labels.index(ref_label)][2]
    if ref_mean is None:
        raise ValueError(f"Reference level {ref_label!r} has no data.")
    contrasts = []
    for level, _, mean in summary:
        if level == ref_label:
            continue
        diff = None if mean is None else round(mean - ref_mean, 3)
        contrasts.append((level, diff))
    return contrasts


def value_extents(x=None, y=None, orient=None, order=None):
    axis = infer_orient(x, y, orient, require_numeric=True)
    _, levels = categorical_axis_levels(x, y, axis, order)
    positions = category_positions(x, y, axis, order)
    dependent = y if axis == "x" else x
    values = pd.to_numeric(
        pd.Series(dependent).reset_index(drop=True), errors="coerce"
    ).astype(float)
    lows = [None] * len(levels)
    highs = [None] * len(levels)
    for pos, val in zip(positions, values):
        if pos is None or np.isnan(val):
            continue
        val = float(val)
        lows[pos] = val if lows[pos] is None else min(lows[pos], val)
        highs[pos] = val if highs[pos] is None else max(highs[pos], val)
    return [(level, lo, hi) for level, lo, hi in zip(levels, lows, highs)]
