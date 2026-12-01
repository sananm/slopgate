import re
import warnings
from types import SimpleNamespace

import numpy as np
import matplotlib as mpl

from seaborn._core.typing import default, deprecated
from seaborn.categorical import _CategoricalPlotter, normalize_kwargs
from seaborn.pointplot_layout import resolved_line_kws


def errorbar_kws(err_kws=None, errcolor=None, errwidth=deprecated, capsize=0, scale=deprecated, plot_kws=None):
    kws = {} if err_kws is None else normalize_kwargs(dict(err_kws), mpl.lines.Line2D)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        kws, capsize = _CategoricalPlotter._err_kws_backcompat(None, kws, errcolor, errwidth, capsize)
    line = dict(resolved_line_kws(scale=scale, plot_kws=plot_kws))
    kws.setdefault("linewidth", line["linewidth"])
    out = []
    for key in sorted(kws):
        val = kws[key]
        if isinstance(val, (int, float, np.number)) and not isinstance(val, bool):
            val = round(float(val), 4)
        out.append((key, val))
    return out, round(float(capsize), 4)


def errbar_colors(levels=None, palette=None, color=None, errcolor=default):
    if levels is None or palette is None:
        keys = [None] if levels is None else list(levels)
        lookup = None
    else:
        keys = list(levels)
        if isinstance(palette, dict):
            lookup = {k: palette[k] for k in keys}
        else:
            lookup = dict(zip(keys, palette))
    if errcolor is default:
        out = []
        for k in keys:
            c = lookup[k] if lookup else color
            rgb = None if c is None else tuple(round(float(v), 4) for v in mpl.colors.to_rgb(c))
            out.append((k, rgb))
        return out
    is_auto = errcolor is None or (isinstance(errcolor, str) and errcolor in ("auto", "gray"))
    hue_map = SimpleNamespace(lookup_table=lookup or None)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", FutureWarning)
        resolved = _CategoricalPlotter._complement_color(None, errcolor, color, hue_map)
    if is_auto and resolved is not None:
        resolved = tuple(round(float(v), 4) for v in resolved)
    return [(k, resolved) for k in keys]


def deprecation_report(scale=deprecated, join=deprecated, errcolor=None, errwidth=deprecated, capsize=0):
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        _CategoricalPlotter._point_kwargs_backcompat(None, scale, join, {})
        _CategoricalPlotter._err_kws_backcompat(None, {}, errcolor, errwidth, capsize)
    out = []
    for w in caught:
        match = re.search(r"`(\w+)", str(w.message))
        name = match.group(1) if match else None
        out.append((name, w.category.__name__))
    return out
