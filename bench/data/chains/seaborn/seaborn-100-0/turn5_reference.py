from types import SimpleNamespace

import numpy as np
import pandas as pd
import matplotlib as mpl

from seaborn._base import HueMapping, SizeMapping, variable_type
from seaborn.utils import remove_na
from seaborn.dual_semantics import scale_offsets


def hue_scale_kind(values, palette=None, norm=None, input_format="long"):
    data = pd.Series(values)
    if remove_na(data).empty:
        return None
    hue_map = HueMapping(SimpleNamespace(plot_data={}))
    kind = str(hue_map.infer_map_type(palette, norm, input_format, variable_type(data)))
    if kind != "numeric":
        return (kind, None, None)
    _, _, resolved, _ = hue_map.numeric_mapping(data, palette, norm)
    if not isinstance(resolved, mpl.colors.Normalize):
        return (kind, None, None)
    return (kind, round(float(resolved.vmin), 4), round(float(resolved.vmax), 4))


def query_swatch_report(values, queries, palette=None, hue_norm=None, sizes=None, size_norm=None, size_range=(1.0, 2.0)):
    offsets = scale_offsets(
        values, queries, hue_norm=hue_norm, sizes=sizes, size_norm=size_norm, size_range=size_range
    )
    if not offsets:
        return []
    data = pd.Series(values)
    hue_plotter = SimpleNamespace(
        plot_data={"hue": data},
        var_types={"hue": variable_type(data)},
        input_format="long",
    )
    hue_map = HueMapping(hue_plotter, palette=palette, norm=hue_norm)
    if hue_map.map_type != "numeric":
        return []
    size_plotter = SimpleNamespace(
        plot_data={"size": data},
        var_types={"size": variable_type(data)},
        _default_size_range=size_range,
    )
    size_map = SizeMapping(size_plotter, sizes=sizes, norm=size_norm)
    out = []
    for q, _, _, offset in offsets:
        color = mpl.colors.to_hex(hue_map._lookup_single(q))
        size = float(size_map._lookup_single(q))
        out.append((q, color, None if np.isnan(size) else round(size, 4), offset))
    return out


def hue_lookup_sources(values, queries, palette=None, norm=None):
    data = pd.Series(values)
    plotter = SimpleNamespace(
        plot_data={"hue": data},
        var_types={"hue": variable_type(data)},
        input_format="long",
    )
    hue_map = HueMapping(plotter, palette=palette, norm=norm)
    if hue_map.map_type is None:
        return []
    cands = remove_na(pd.Series(list(queries), dtype=object)).tolist()
    out = []
    for q in cands:
        if q in hue_map.lookup_table:
            out.append((q, "level"))
            continue
        if hue_map.norm is None:
            out.append((q, "blank"))
            continue
        normed = hue_map.norm(q)
        if np.ma.is_masked(normed) or np.isnan(float(normed)):
            out.append((q, "blank"))
        elif 0.0 <= float(normed) <= 1.0:
            out.append((q, "interpolated"))
        else:
            out.append((q, "clipped"))
    return out
