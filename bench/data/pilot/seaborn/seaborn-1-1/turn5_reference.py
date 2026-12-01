import re
import warnings
from types import SimpleNamespace

import numpy as np

from seaborn._core.typing import default, deprecated
from seaborn.categorical import _CategoricalPlotter
from seaborn.pointplot_spec import modern_kwargs


def modernize_pointplot(scale=deprecated, join=deprecated, errcolor=None, errwidth=deprecated,
                        capsize=0, plot_kws=None, err_kws=None):
    subs = modern_kwargs(scale=scale, join=join, errcolor=errcolor, errwidth=errwidth, capsize=capsize)
    plot = {} if plot_kws is None else dict(plot_kws)
    err = {} if err_kws is None else dict(err_kws)
    plot.update(subs["plot_kws"])
    err.update(subs["err_kws"])
    result = {}
    for name, src in (("plot_kws", plot), ("err_kws", err)):
        clean = {}
        for key in sorted(src):
            val = src[key]
            if isinstance(val, (int, float, np.number)) and not isinstance(val, bool):
                val = round(float(val), 4)
            clean[key] = val
        result[name] = clean
    result["capsize"] = subs["capsize"]
    return result


def violin_norm_args(scale=deprecated, scale_hue=deprecated, density_norm="area", common_norm=False):
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        dn, cn = _CategoricalPlotter._violin_scale_backcompat(
            None, scale, scale_hue, density_norm, common_norm
        )
    replaced = []
    for w in caught:
        match = re.search(r"`(\w+)`", str(w.message))
        if match:
            replaced.append(match.group(1))
    return (dn, cn, tuple(replaced))


def hue_error_styles(levels, palette=None, color=None, markers=default, linestyles=default,
                     errcolor="auto", plot_kws=None):
    kws = {} if plot_kws is None else dict(plot_kws)
    if levels is None:
        keys = [None]
        hue_map = SimpleNamespace(levels=None, lookup_table=None)
        fake = SimpleNamespace(variables={}, _hue_map=hue_map)
    else:
        keys = list(levels)
        if palette is None:
            lookup = None
        elif isinstance(palette, dict):
            lookup = {k: palette[k] for k in keys}
        else:
            lookup = dict(zip(keys, palette))
        hue_map = SimpleNamespace(levels=keys, lookup_table=lookup or None)
        fake = SimpleNamespace(variables={"hue": "hue"}, _hue_map=hue_map)
    marker_map = _CategoricalPlotter._map_prop_with_hue(fake, "marker", markers, "o", kws)
    style_map = _CategoricalPlotter._map_prop_with_hue(fake, "linestyle", linestyles, "-", kws)
    is_auto = errcolor is None or errcolor is default or (
        isinstance(errcolor, str) and errcolor in ("auto", "gray")
    )
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", FutureWarning)
        resolved = _CategoricalPlotter._complement_color(fake, errcolor, color, hue_map)
    if is_auto and resolved is not None:
        resolved = tuple(round(float(v), 4) for v in resolved)
    return [(k, marker_map.get(k), style_map.get(k), resolved) for k in keys]
