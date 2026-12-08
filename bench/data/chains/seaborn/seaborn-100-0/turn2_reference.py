from types import SimpleNamespace

import numpy as np
import pandas as pd

from seaborn._base import SizeMapping, variable_type
from seaborn.utils import remove_na
from seaborn.size_semantics import size_lookup_table, size_for_value, size_level_for


def size_roundtrip_mismatches(values, sizes=None, norm=None, size_range=(1.0, 2.0)):
    data = pd.Series(values)
    plotter = SimpleNamespace(
        plot_data={"size": data},
        var_types={"size": variable_type(data)},
        _default_size_range=size_range,
    )
    mapping = SizeMapping(plotter, sizes=sizes, norm=norm)
    if mapping.levels is None:
        return []
    out = []
    for level in mapping.levels:
        size = float(mapping._lookup_single(level))
        back = size_level_for(values, size, sizes=sizes, norm=norm, size_range=size_range)
        key = level.item() if isinstance(level, np.generic) else level
        expected = round(float(key), 4) if mapping.map_type == "numeric" else key
        if back != expected:
            out.append((key, back))
    return out


def size_rank_levels(values, sizes=None, order=None, size_range=(1.0, 2.0)):
    table = size_lookup_table(values, sizes=sizes, order=order, size_range=size_range)
    if not table:
        return []
    distinct = sorted({size for _, size in table}, reverse=True)
    rank_of = {size: i + 1 for i, size in enumerate(distinct)}
    ranked = []
    for level, size in table:
        ranked.append((level, rank_of[size]))
    return ranked


def size_overflow_values(values, candidates, sizes=None, norm=None, size_range=(1.0, 2.0)):
    data = pd.Series(values)
    plotter = SimpleNamespace(
        plot_data={"size": data},
        var_types={"size": variable_type(data)},
        _default_size_range=size_range,
    )
    mapping = SizeMapping(plotter, sizes=sizes, norm=norm)
    cands = remove_na(pd.Series(list(candidates), dtype=object)).tolist()
    if mapping.levels is None:
        return cands
    out = []
    for c in cands:
        size = size_for_value(values, c, sizes=sizes, norm=norm, size_range=size_range)
        if size is None:
            out.append(c)
            continue
        if mapping.map_type == "numeric":
            vmin, vmax = mapping.norm.vmin, mapping.norm.vmax
            if c < vmin or c > vmax:
                out.append(c)
    return out
