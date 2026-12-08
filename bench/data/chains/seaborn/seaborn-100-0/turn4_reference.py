from types import SimpleNamespace

import numpy as np
import pandas as pd
import matplotlib as mpl

from seaborn._base import HueMapping, SizeMapping, variable_type
from seaborn.utils import remove_na
from seaborn.size_semantics import size_for_value
from seaborn.semantic_alignment import hue_size_fractions


def swatch_table(values, queries, palette=None, hue_norm=None, sizes=None, size_norm=None, size_range=(1.0, 2.0)):
    data = pd.Series(values)
    hue_plotter = SimpleNamespace(
        plot_data={"hue": data},
        var_types={"hue": variable_type(data)},
        input_format="long",
    )
    hue_map = HueMapping(hue_plotter, palette=palette, norm=hue_norm)
    size_plotter = SimpleNamespace(
        plot_data={"size": data},
        var_types={"size": variable_type(data)},
        _default_size_range=size_range,
    )
    size_map = SizeMapping(size_plotter, sizes=sizes, norm=size_norm)
    if hue_map.map_type != "numeric" or size_map.levels is None or size_map.map_type != "numeric":
        return []
    qs = list(queries)
    colors = hue_map(qs)
    sized = size_map(qs)
    out = []
    for q, color, size in zip(qs, colors, sized):
        size = float(size)
        out.append((q, mpl.colors.to_hex(color), None if np.isnan(size) else round(size, 4)))
    return out


def scale_offsets(values, queries, hue_norm=None, sizes=None, size_norm=None, size_range=(1.0, 2.0)):
    data = pd.Series(values)
    hue_plotter = SimpleNamespace(
        plot_data={"hue": data},
        var_types={"hue": variable_type(data)},
        input_format="long",
    )
    hue_map = HueMapping(hue_plotter, norm=hue_norm)
    size_plotter = SimpleNamespace(
        plot_data={"size": data},
        var_types={"size": variable_type(data)},
        _default_size_range=size_range,
    )
    size_map = SizeMapping(size_plotter, sizes=sizes, norm=size_norm)
    if hue_map.map_type != "numeric" or size_map.levels is None or size_map.map_type != "numeric":
        return []
    lo, hi = size_map.size_range
    cands = remove_na(pd.Series(list(queries), dtype=object)).tolist()
    out = []
    for q in cands:
        hue_pos = float(hue_map.norm(q))
        size = float(size_map._lookup_single(q))
        size_pos = 0.0 if hi == lo else (size - lo) / (hi - lo)
        out.append((q, round(hue_pos, 4), round(size_pos, 4), round(hue_pos - size_pos, 4)))
    return out


def most_divergent_level(values, palette=None, hue_norm=None, sizes=None, size_norm=None, size_range=(1.0, 2.0)):
    fractions = hue_size_fractions(
        values, hue_norm=hue_norm, sizes=sizes, size_norm=size_norm, size_range=size_range
    )
    if not fractions:
        return None
    best = None
    for level, hue_frac, size_frac in fractions:
        gap = round(hue_frac - size_frac, 4)
        if best is None or abs(gap) > abs(best[1]):
            best = (level, gap)
    data = pd.Series(values)
    hue_plotter = SimpleNamespace(
        plot_data={"hue": data},
        var_types={"hue": variable_type(data)},
        input_format="long",
    )
    hue_map = HueMapping(hue_plotter, palette=palette, norm=hue_norm)
    color = mpl.colors.to_hex(hue_map._lookup_single(best[0]))
    size = size_for_value(values, best[0], sizes=sizes, norm=size_norm, size_range=size_range)
    return (best[0], color, size, best[1])
