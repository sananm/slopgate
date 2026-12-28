import numpy as np
import pandas as pd
from seaborn._core.properties import PROPERTIES
from seaborn._core.rules import categorical_order
from seaborn._core.scales import Boolean, Nominal


def level_values(data, prop, values=None):
    vector = pd.Series(data)
    p = PROPERTIES[prop]
    scale = p.infer_scale(values, vector)
    if isinstance(scale, Boolean):
        levels = [True, False]
        out = p._get_values(scale, levels)
    elif isinstance(scale, Nominal):
        levels = categorical_order(vector, scale.order)
        out = p._get_values(scale, levels)
    else:
        levels = sorted(vector.dropna().unique())
        if not levels:
            return []
        lo, hi = levels[0], levels[-1]
        span = hi - lo
        norm = [(x - lo) / span if span else 0.0 for x in levels]
        out = p.get_mapping(scale, vector)(np.asarray(norm, float))
    result = []
    for level, val in zip(levels, out):
        level = level.item() if hasattr(level, "item") else level
        result.append((level, round(float(val), 4)))
    return result


def mapped_column(data, prop, values=None):
    vector = pd.Series(data)
    p = PROPERTIES[prop]
    scale = p.infer_scale(values, vector)
    mapping = p.get_mapping(scale, vector)
    if isinstance(scale, Boolean):
        x = [float(v) if pd.notna(v) else np.nan for v in vector]
    elif isinstance(scale, Nominal):
        levels = categorical_order(vector, scale.order)
        x = [levels.index(v) if pd.notna(v) and v in levels else np.nan for v in vector]
    else:
        num = vector.astype(float)
        lo, hi = num.min(), num.max()
        x = (num - lo) / (hi - lo) if hi > lo else num * 0.0
    out = mapping(np.asarray(x, float))
    return [None if np.isnan(v) else round(float(v), 4) for v in out]


def extreme_levels(data, prop, values=None):
    vector = pd.Series(data)
    p = PROPERTIES[prop]
    scale = p.infer_scale(values, vector)
    if isinstance(scale, Boolean):
        levels = [True, False]
        vals = list(p._get_values(scale, levels))
    elif isinstance(scale, Nominal):
        levels = categorical_order(vector, scale.order)
        vals = list(p._get_values(scale, levels))
    else:
        levels = sorted(vector.dropna().unique())
        vals = list(p.get_mapping(scale, vector)(np.linspace(0, 1, len(levels)))) if len(levels) > 1 else [0.0] * len(levels)
    if not levels:
        return (None, None)
    hi = levels[vals.index(max(vals))]
    lo = levels[vals.index(min(vals))]
    native = lambda v: v.item() if hasattr(v, "item") else v
    return (native(hi), native(lo))
