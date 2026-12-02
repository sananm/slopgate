import numpy as np
import pandas as pd

from seaborn._base import infer_orient
from seaborn.category_axes import category_positions
from seaborn.category_contrasts import value_extents


def extent_widths(x=None, y=None, orient=None, order=None):
    extents = value_extents(x, y, orient, order)
    widths = []
    for level, lo, hi in extents:
        if lo is None or hi is None:
            widths.append((level, None))
        else:
            widths.append((level, round(float(hi - lo), 3)))
    return widths


def overlapping_pairs(x=None, y=None, orient=None, order=None):
    extents = [
        (level, lo, hi)
        for level, lo, hi in value_extents(x, y, orient, order)
        if lo is not None and hi is not None
    ]
    pairs = []
    for i, (a, a_lo, a_hi) in enumerate(extents):
        for b, b_lo, b_hi in extents[i + 1:]:
            if a_lo <= b_hi and b_lo <= a_hi:
                pairs.append((a, b))
    return pairs


def rescale_within_levels(x=None, y=None, orient=None, order=None):
    axis = infer_orient(x, y, orient, require_numeric=True)
    extents = value_extents(x, y, axis, order)
    positions = category_positions(x, y, axis, order)
    dependent = y if axis == "x" else x
    values = pd.to_numeric(
        pd.Series(dependent).reset_index(drop=True), errors="coerce"
    ).astype(float)
    scaled = []
    for pos, val in zip(positions, values):
        if pos is None or np.isnan(val):
            scaled.append(None)
            continue
        _, lo, hi = extents[pos]
        span = hi - lo
        if span == 0:
            scaled.append(0.0)
        else:
            scaled.append(round((float(val) - lo) / span, 3))
    return scaled
