import warnings

import numpy as np
import matplotlib as mpl

from seaborn._core.typing import default, deprecated
from seaborn.categorical import _CategoricalPlotter, normalize_kwargs
from seaborn.point_styles import map_hue_styles, dodge_offsets


def resolved_line_kws(scale=deprecated, join=deprecated, plot_kws=None):
    kws = {} if plot_kws is None else dict(plot_kws)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        _CategoricalPlotter._point_kwargs_backcompat(None, scale, join, kws)
    kws = normalize_kwargs(kws, mpl.lines.Line2D)
    kws.setdefault("linewidth", mpl.rcParams["lines.linewidth"] * 1.8)
    kws.setdefault("markeredgewidth", kws["linewidth"] * 0.75)
    kws.setdefault("markersize", kws["linewidth"] * np.sqrt(2 * np.pi))
    kws.pop("marker", None)
    kws.pop("linestyle", None)
    out = []
    for key in sorted(kws):
        val = kws[key]
        if isinstance(val, (int, float, np.number)) and not isinstance(val, bool):
            val = round(float(val), 4)
        out.append((key, val))
    return out


def hue_line_styles(levels, markers=default, linestyles=default, join=deprecated, plot_kws=None):
    kws = {} if plot_kws is None else dict(plot_kws)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        _CategoricalPlotter._point_kwargs_backcompat(None, deprecated, join, kws)
    kws = normalize_kwargs(kws, mpl.lines.Line2D)
    if levels is not None:
        levels = list(levels)
    return map_hue_styles(levels, markers, linestyles, kws)


def dodged_positions(levels, positions, dodge=True, log_scale=None):
    levels = list(levels)
    base = np.asarray(positions, dtype=float)
    if log_scale is None or log_scale is False:
        trans = base
        b = None
    else:
        b = 10.0 if log_scale is True else float(log_scale)
        if b == 10:
            trans = np.log10(base)
        elif b == 2:
            trans = np.log2(base)
        else:
            trans = np.log(base) / np.log(b)
    offsets = dodge_offsets(levels, list(trans), dodge)
    out = []
    for level, off in zip(levels, offsets):
        shifted = trans + off
        vals = shifted if b is None else np.power(b, shifted)
        out.append((level, tuple(round(float(v), 4) for v in vals)))
    return out
