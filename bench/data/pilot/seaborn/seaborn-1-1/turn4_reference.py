import warnings

import numpy as np

from seaborn._core.typing import default, deprecated
from seaborn.categorical import _CategoricalPlotter
from seaborn.pointplot_layout import resolved_line_kws, hue_line_styles
from seaborn.pointplot_errbars import errorbar_kws, errbar_colors


def hue_point_specs(levels, palette=None, color=None, markers=default, linestyles=default,
                    scale=deprecated, join=deprecated, plot_kws=None):
    shared = resolved_line_kws(scale=scale, join=join, plot_kws=plot_kws)
    styles = hue_line_styles(levels, markers, linestyles, join=join, plot_kws=plot_kws)
    colors = dict(errbar_colors(levels=levels, palette=palette, color=color))
    out = []
    for level, marker, linestyle in styles:
        props = dict(shared)
        props["marker"] = marker
        props["linestyle"] = linestyle
        rgb = colors.get(level)
        if rgb is not None:
            props["color"] = rgb
        out.append((level, tuple(sorted(props.items()))))
    return out


def errbar_specs(levels, palette=None, color=None, err_kws=None, errcolor=None,
                 errwidth=deprecated, capsize=0, scale=deprecated, plot_kws=None):
    auto = isinstance(errcolor, str) and errcolor in ("auto", "gray")
    kws, cap = errorbar_kws(
        err_kws=err_kws, errcolor=None if auto else errcolor, errwidth=errwidth,
        capsize=capsize, scale=scale, plot_kws=plot_kws,
    )
    base = dict(kws)
    fills = errbar_colors(levels=levels, palette=palette, color=color,
                          errcolor="auto" if auto else default)
    specs = []
    for level, rgb in fills:
        props = dict(base)
        if rgb is not None:
            props.setdefault("color", rgb)
        specs.append((level, tuple(sorted(props.items()))))
    return cap, specs


def modern_kwargs(scale=deprecated, join=deprecated, errcolor=None, errwidth=deprecated, capsize=0):
    line = {}
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        _CategoricalPlotter._point_kwargs_backcompat(None, scale, join, line)
        err, cap = _CategoricalPlotter._err_kws_backcompat(None, {}, errcolor, errwidth, capsize)
    result = {}
    for name, src in (("plot_kws", line), ("err_kws", err)):
        clean = {}
        for key in sorted(src):
            val = src[key]
            if isinstance(val, (int, float, np.number)) and not isinstance(val, bool):
                val = round(float(val), 4)
            clean[key] = val
        result[name] = clean
    result["capsize"] = round(float(cap), 4)
    return result
