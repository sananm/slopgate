import numpy as np
import pandas as pd
from seaborn._core.groupby import GroupBy
from seaborn._core.interval_levels import level_values
from seaborn._core.properties import PROPERTIES
from seaborn._core.scales import Nominal


def group_value_grid(data, mappings):
    frame = pd.DataFrame(data)
    grouper, groups = GroupBy(list(mappings))._get_groups(frame)
    names = [grouper] if isinstance(grouper, str) else list(grouper)
    tables = {v: dict(level_values(frame[v], mappings[v])) for v in names}
    rows = []
    for combo in groups:
        combo = combo if isinstance(combo, tuple) else (combo,)
        combo = tuple(c.item() if hasattr(c, "item") else c for c in combo)
        vals = tuple(tables[v][c] for v, c in zip(names, combo))
        rows.append((combo, vals))
    return rows


def code_values(data, prop, codes, values=None):
    vector = pd.Series(data)
    p = PROPERTIES[prop]
    scale = Nominal(values)
    mapping = p._get_nominal_mapping(scale, vector)
    x = np.array([np.nan if c is None else c for c in codes], float)
    out = mapping(x)
    return [None if np.isnan(v) else round(float(v), 4) for v in out]


def level_spacing(n, prop, values=None):
    if n < 2:
        return []
    p = PROPERTIES[prop]
    scale = Nominal(values)
    vals = [float(v) for v in p._get_values(scale, list(range(n)))]
    gaps = [vals[i] - vals[i + 1] for i in range(n - 1)]
    return [round(g, 4) for g in gaps]
