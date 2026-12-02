import numpy as np
import pandas as pd

from seaborn._base import categorical_order, infer_orient, variable_type


def categorical_axis_levels(x=None, y=None, orient=None, order=None):
    axis = infer_orient(x, y, orient, require_numeric=False)
    vector = x if axis == "x" else y
    if vector is None:
        # scale_categorical fills a missing categorical axis with "" values
        return axis, [""]
    series = pd.Series(vector).reset_index(drop=True)
    cat_data = series.dropna()
    if order is None and variable_type(cat_data) == "numeric":
        cat_data = cat_data.sort_values(kind="mergesort")
    levels = categorical_order(cat_data, order)
    # Same as scale_categorical: get the order first, then cast the Index to str
    levels = pd.Index(levels, name=axis).astype(str)
    return axis, [str(level) for level in levels]


def category_positions(x=None, y=None, orient=None, order=None):
    axis, levels = categorical_axis_levels(x, y, orient, order)
    vector = x if axis == "x" else y
    if vector is None:
        other = y if axis == "x" else x
        n = 0 if other is None else len(pd.Series(other))
        return [0] * n
    series = pd.Series(vector).reset_index(drop=True)
    valid = series.dropna().astype(str)
    lookup = {level: i for i, level in enumerate(levels)}
    positions = []
    for i in range(len(series)):
        if i in valid.index:
            positions.append(lookup.get(str(valid[i])))
        else:
            positions.append(None)
    return positions


def category_summary(x=None, y=None, orient=None, order=None):
    axis = infer_orient(x, y, orient, require_numeric=True)
    _, levels = categorical_axis_levels(x, y, axis, order)
    positions = category_positions(x, y, axis, order)
    dependent = y if axis == "x" else x
    values = pd.to_numeric(
        pd.Series(dependent).reset_index(drop=True), errors="coerce"
    ).astype(float)
    buckets = [[] for _ in levels]
    for pos, val in zip(positions, values):
        if pos is None or np.isnan(val):
            continue
        buckets[pos].append(float(val))
    summary = []
    for level, bucket in zip(levels, buckets):
        mean = round(float(np.mean(bucket)), 3) if bucket else None
        summary.append((level, len(bucket), mean))
    return summary
