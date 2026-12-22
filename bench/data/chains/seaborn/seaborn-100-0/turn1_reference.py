from types import SimpleNamespace

import numpy as np
import pandas as pd

from seaborn._base import SizeMapping, variable_type


def size_lookup_table(values, sizes=None, order=None, norm=None, size_range=(1.0, 2.0)):
    data = pd.Series(values)
    plotter = SimpleNamespace(
        plot_data={"size": data},
        var_types={"size": variable_type(data)},
        _default_size_range=size_range,
    )
    mapping = SizeMapping(plotter, sizes=sizes, order=order, norm=norm)
    if mapping.levels is None:
        return []
    table = []
    for level in mapping.levels:
        size = float(mapping.lookup_table[level])
        key = level.item() if isinstance(level, np.generic) else level
        table.append((key, round(size, 4)))
    return table


def size_for_value(values, value, sizes=None, norm=None, size_range=(1.0, 2.0)):
    data = pd.Series(values)
    plotter = SimpleNamespace(
        plot_data={"size": data},
        var_types={"size": variable_type(data)},
        _default_size_range=size_range,
    )
    mapping = SizeMapping(plotter, sizes=sizes, norm=norm)
    if mapping.levels is None:
        return None
    if mapping.map_type != "numeric" and value not in mapping.lookup_table:
        return None
    size = float(mapping._lookup_single(value))
    if np.isnan(size):
        return None
    return round(size, 4)


def size_level_for(values, size, sizes=None, norm=None, size_range=(1.0, 2.0)):
    data = pd.Series(values)
    plotter = SimpleNamespace(
        plot_data={"size": data},
        var_types={"size": variable_type(data)},
        _default_size_range=size_range,
    )
    mapping = SizeMapping(plotter, sizes=sizes, norm=norm)
    if mapping.levels is None:
        return None
    if mapping.map_type == "numeric":
        lo, hi = mapping.size_range
        frac = (size - lo) / (hi - lo)
        frac = min(max(frac, 0.0), 1.0)
        return round(float(mapping.norm.inverse(frac)), 4)
    best = min(
        mapping.levels,
        key=lambda lvl: abs(float(mapping.lookup_table[lvl]) - size),
    )
    return best.item() if isinstance(best, np.generic) else best
