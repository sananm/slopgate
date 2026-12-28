import numpy as np
import pandas as pd
from matplotlib.colors import to_hex, to_rgba

from seaborn._base import categorical_order
from seaborn._statistics import Histogram
from seaborn.bivariate_bins import hue_layer_limits, joint_bin_edges
from seaborn.bivariate_norms import discrete_axes
from seaborn.distributions import _DistributionPlotter


def hue_legend_entries(x, y, hue, palette=None, order=None):
    frame = pd.DataFrame({"x": x, "y": y, "hue": hue})
    plotter = _DistributionPlotter(data=frame, variables={"x": "x", "y": "y", "hue": "hue"})
    plotter.map_hue(palette=palette, order=order)
    hue_map = plotter._hue_map
    entries = []
    for level in hue_map.levels:
        facecolor = to_rgba(hue_map(level), 1)
        entries.append((str(level), to_hex(facecolor)))
    return entries


def hue_layer_styles(x, y, hue, palette=None, bins="auto", binwidth=None, binrange=None,
                     discrete=None, stat="count", thresh=0, pthresh=None, pmax=None,
                     common_norm=True):
    frame = pd.DataFrame({"x": x, "y": y, "hue": hue})
    plotter = _DistributionPlotter(data=frame, variables={"x": "x", "y": "y", "hue": "hue"})
    plotter.map_hue(palette=palette)
    limits = hue_layer_limits(x, y, hue, bins=bins, binwidth=binwidth, binrange=binrange,
                              discrete=discrete, stat=stat, thresh=thresh, pthresh=pthresh,
                              pmax=pmax, common_norm=common_norm)
    styles = []
    for level, threshold, vmax, visible in limits:
        color = to_hex(plotter._hue_map(level))
        styles.append((level, color, threshold, vmax, visible))
    return styles


def layer_visibility_grid(x, y, hue, level, bins="auto", binwidth=None, binrange=None,
                          discrete=None, thresh=0, pthresh=None, pmax=None, common_norm=True):
    frame = pd.DataFrame({"x": x, "y": y, "hue": hue}).dropna()
    xs, ys, hs = frame["x"].tolist(), frame["y"].tolist(), frame["hue"].tolist()
    limits = {
        lvl: thr for lvl, thr, _, _ in hue_layer_limits(
            xs, ys, hs, bins=bins, binwidth=binwidth, binrange=binrange, discrete=discrete,
            stat="count", thresh=thresh, pthresh=pthresh, pmax=pmax, common_norm=common_norm,
        )
    }
    if level not in limits:
        raise KeyError(level)
    x_edges, y_edges = joint_bin_edges(xs, ys, bins=bins, binwidth=binwidth,
                                       binrange=binrange, discrete=discrete)
    coords = []
    for axis, is_cat in zip(["x", "y"], discrete_axes(xs, ys)):
        values = frame[axis]
        if is_cat:
            order = categorical_order(values)
            values = values.map({lvl: i for i, lvl in enumerate(order)})
        coords.append(values.to_numpy(dtype=float))
    estimator = Histogram(stat="count")
    estimator.bin_kws = dict(bins=(np.asarray(x_edges), np.asarray(y_edges)))
    mask = (frame["hue"] == level).to_numpy()
    heights, _ = estimator(coords[0][mask], coords[1][mask])
    threshold = limits[level]
    if threshold is None:
        visible = np.ones(heights.shape, dtype=bool)
    else:
        visible = ~np.ma.getmaskarray(np.ma.masked_less_equal(heights, threshold))
    return [[bool(v) for v in row] for row in visible.T]
