import warnings
from types import SimpleNamespace

import numpy as np

from seaborn._core.typing import default
from seaborn.categorical import _CategoricalPlotter


def map_hue_styles(levels, markers=default, linestyles=default, plot_kws=None):
    plot_kws = {} if plot_kws is None else dict(plot_kws)
    if levels is None:
        keys = [None]
        fake = SimpleNamespace(variables={}, _hue_map=SimpleNamespace(levels=None))
    else:
        keys = list(levels)
        fake = SimpleNamespace(variables={"hue": "hue"}, _hue_map=SimpleNamespace(levels=keys))
    marker_map = _CategoricalPlotter._map_prop_with_hue(fake, "marker", markers, "o", plot_kws)
    style_map = _CategoricalPlotter._map_prop_with_hue(fake, "linestyle", linestyles, "-", plot_kws)
    return [(k, marker_map.get(k), style_map.get(k)) for k in keys]


def dodge_offsets(levels, positions=None, dodge=True):
    n = len(levels)
    if dodge is True:
        dodge = .025 * n
    if not dodge or n < 2:
        return [0.0] * n
    if positions is None:
        native_width = 1.0
    else:
        uniq = np.unique(np.asarray(positions, dtype=float))
        native_width = float(np.nanmin(np.diff(uniq))) if len(uniq) > 1 else 1.0
    step = dodge / (n - 1)
    return [round(float((-dodge / 2 + step * i) * native_width), 4) for i in range(n)]


def complement_gray(colors=None, base_color=None, color="auto"):
    if colors is None or len(colors) == 0:
        lookup = None
    else:
        lookup = {i: c for i, c in enumerate(colors)}
    hue_map = SimpleNamespace(lookup_table=lookup)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", FutureWarning)
        out = _CategoricalPlotter._complement_color(None, color, base_color, hue_map)
    if out is None:
        return None
    if isinstance(out, tuple) and all(isinstance(v, (int, float, np.floating)) for v in out):
        return tuple(round(float(v), 4) for v in out)
    return out
