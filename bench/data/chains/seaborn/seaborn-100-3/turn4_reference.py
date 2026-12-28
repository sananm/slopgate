import warnings

import pandas as pd
import matplotlib as mpl

from seaborn._base import HueMapping, categorical_order, variable_type
from seaborn.axisgrid import PairGrid
from seaborn.semantic_diagnostics import hue_legend_summary


def hue_color_table(values, palette, order=None):
    data = pd.Series(list(values))
    # categorical_mapping only needs self for _check_list_length (SemanticMapping)
    mapping = HueMapping.__new__(HueMapping)
    if isinstance(palette, list):
        palette = list(palette)
    elif isinstance(palette, dict):
        palette = dict(palette)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", UserWarning)
        levels, lookup = mapping.categorical_mapping(data, palette, order)
    return [(str(level), mpl.colors.to_hex(lookup[level])) for level in levels]


def column_roles(data):
    frame = pd.DataFrame(data)
    # _find_numeric_cols does not use self
    numeric = set(PairGrid._find_numeric_cols(None, frame))
    rows = []
    for col in frame.columns:
        if col in numeric:
            rows.append((str(col), "numeric", None))
        else:
            vector = frame[col]
            role = str(variable_type(vector))
            rows.append((str(col), role, len(categorical_order(vector))))
    return rows


def hue_color_summary(x, y, hue=None, palette=None, norm=None, legend="auto"):
    summary = hue_legend_summary(x, y, hue, palette, norm, legend)
    result = dict(summary)
    colors = []
    if hue is not None and summary["hue_map"] == "categorical" and summary["labels"]:
        by_label = dict(hue_color_table(list(hue), palette))
        for label in summary["labels"]:
            if label in by_label:
                colors.append((label, by_label[label]))
    result["colors"] = colors
    return result
