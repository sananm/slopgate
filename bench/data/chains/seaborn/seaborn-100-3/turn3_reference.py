import warnings

import pandas as pd

from seaborn._base import SizeMapping, VectorPlotter, infer_orient, variable_type
from seaborn.legend_semantics import hue_legend_labels, hue_map_type


def orientation_report(x=None, y=None, orient=None, require_numeric=True):
    types = []
    for vector in (x, y):
        types.append(None if vector is None else str(variable_type(vector)))
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", UserWarning)
        try:
            inferred = infer_orient(x, y, orient, require_numeric)
        except TypeError:
            inferred = None
    return types[0], types[1], inferred


def size_levels(values, sizes=None, order=None):
    data = pd.Series(list(values))
    # categorical_mapping needs a SizeMapping (for _check_list_length) whose
    # plotter supplies _default_size_range when sizes is None
    mapping = SizeMapping.__new__(SizeMapping)
    mapping.plotter = VectorPlotter()
    if isinstance(sizes, list):
        sizes = list(sizes)
    elif isinstance(sizes, dict):
        sizes = dict(sizes)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", UserWarning)
        levels, lookup = mapping.categorical_mapping(data, sizes, order)
    return [(str(level), round(float(lookup[level]), 4)) for level in levels]


def hue_legend_summary(x, y, hue=None, palette=None, norm=None, legend="auto"):
    lengths = {len(v) for v in (x, y, hue) if v is not None}
    if len(lengths) > 1:
        raise ValueError("`x`, `y` and `hue` must have the same length.")
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", UserWarning)
        orient = infer_orient(x, y, require_numeric=False)
    if hue is None:
        return {"orient": orient, "hue_map": None, "labels": []}
    hue = list(hue)
    map_type = hue_map_type(hue, palette, norm)
    labels = hue_legend_labels(hue, palette, norm, legend)
    return {"orient": orient, "hue_map": map_type, "labels": [str(l) for l in labels]}
