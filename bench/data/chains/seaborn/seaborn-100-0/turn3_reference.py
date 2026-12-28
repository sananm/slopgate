import warnings
from types import SimpleNamespace

import pandas as pd

from seaborn._base import HueMapping, SizeMapping, categorical_order, variable_type
from seaborn.utils import remove_na
from seaborn.size_semantics import size_lookup_table
from seaborn.size_diagnostics import size_overflow_values


def hue_size_fractions(values, hue_norm=None, sizes=None, size_norm=None, size_range=(1.0, 2.0)):
    data = pd.Series(values)
    plotter = SimpleNamespace(
        plot_data={"size": data},
        var_types={"size": variable_type(data)},
        _default_size_range=size_range,
    )
    mapping = SizeMapping(plotter, sizes=sizes, norm=size_norm)
    if mapping.levels is None or mapping.map_type != "numeric":
        return []
    table = size_lookup_table(values, sizes=sizes, norm=size_norm, size_range=size_range)
    hue_map = HueMapping(SimpleNamespace(plot_data={}))
    _, _, norm, _ = hue_map.numeric_mapping(pd.to_numeric(data), None, hue_norm)
    lo, hi = mapping.size_range
    out = []
    for level, size in table:
        hue_frac = round(float(norm(level)), 4)
        if hi == lo:
            size_frac = 0.0
        else:
            size_frac = round(float((size - lo) / (hi - lo)), 4)
        out.append((level, hue_frac, size_frac))
    return out


def size_list_cycles(values, sizes, order=None):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", UserWarning)
        table = size_lookup_table(values, sizes=list(sizes), order=order)
        if not table:
            return []
        levels = categorical_order(pd.Series(values), order)
        mapping = SizeMapping(SimpleNamespace(plot_data={}))
        slots = mapping._check_list_length(levels, list(range(len(sizes))), "sizes")
    out = []
    for (level, size), slot in zip(table, slots):
        out.append((level, int(slot), size))
    return out


def hue_size_clip_conflicts(values, candidates, hue_norm=None, size_norm=None, size_range=(1.0, 2.0)):
    data = pd.Series(values)
    plotter = SimpleNamespace(
        plot_data={"size": data},
        var_types={"size": variable_type(data)},
        _default_size_range=size_range,
    )
    mapping = SizeMapping(plotter, norm=size_norm)
    if mapping.levels is None or mapping.map_type != "numeric":
        return []
    clipped = size_overflow_values(values, candidates, norm=size_norm, size_range=size_range)
    hue_map = HueMapping(SimpleNamespace(plot_data={}))
    _, _, norm, _ = hue_map.numeric_mapping(pd.to_numeric(data), None, hue_norm)
    cands = remove_na(pd.Series(list(candidates), dtype=object)).tolist()
    out = []
    for c in cands:
        size_clip = c in clipped
        hue_clip = bool(c < norm.vmin or c > norm.vmax)
        if size_clip and not hue_clip:
            out.append((c, "size"))
        elif hue_clip and not size_clip:
            out.append((c, "hue"))
    return out
