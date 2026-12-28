import numpy as np
import pandas as pd

from seaborn._base import categorical_order
from seaborn._statistics import Histogram
from seaborn.bivariate_norms import discrete_axes, layer_color_limits


def joint_bin_edges(x, y, bins="auto", binwidth=None, binrange=None, discrete=None):
    frame = pd.DataFrame({"x": x, "y": y}).dropna()
    categorical = discrete_axes(frame["x"].tolist(), frame["y"].tolist())
    if discrete is None:
        discrete = categorical
    elif not isinstance(discrete, bool):
        discrete = tuple(bool(d) for d in discrete)
    columns = []
    for axis, is_cat in zip(["x", "y"], categorical):
        values = frame[axis]
        if is_cat:
            order = categorical_order(values)
            values = values.map({level: i for i, level in enumerate(order)})
        columns.append(values.to_numpy(dtype=float))
    estimator = Histogram(bins=bins, binwidth=binwidth, binrange=binrange, discrete=discrete)
    bin_kws = estimator.define_bin_params(columns[0], columns[1], cache=False)
    x_edges, y_edges = bin_kws["bins"]
    return ([float(v) for v in x_edges], [float(v) for v in y_edges])


def hue_layer_limits(x, y, hue, bins="auto", binwidth=None, binrange=None, discrete=None,
                     stat="count", thresh=0, pthresh=None, pmax=None, common_norm=True):
    frame = pd.DataFrame({"x": x, "y": y, "hue": hue}).dropna()
    xs, ys = frame["x"].tolist(), frame["y"].tolist()
    x_edges, y_edges = joint_bin_edges(xs, ys, bins=bins, binwidth=binwidth,
                                       binrange=binrange, discrete=discrete)
    coords = {}
    for axis, is_cat in zip(["x", "y"], discrete_axes(xs, ys)):
        values = frame[axis]
        if is_cat:
            order = categorical_order(values)
            values = values.map({level: i for i, level in enumerate(order)})
        coords[axis] = values.to_numpy(dtype=float)
    estimator = Histogram(stat=stat)
    estimator.bin_kws = dict(bins=(np.asarray(x_edges), np.asarray(y_edges)))
    layers = {}
    for level in categorical_order(frame["hue"]):
        mask = (frame["hue"] == level).to_numpy()
        heights, _ = estimator(coords["x"][mask], coords["y"][mask])
        layers[level] = (heights, int(mask.sum()))
    return layer_color_limits(layers, thresh=thresh, pthresh=pthresh, pmax=pmax,
                              common_norm=common_norm, stat=stat)


def densest_cells(x, y, hue, bins="auto", binwidth=None, binrange=None, discrete=None):
    frame = pd.DataFrame({"x": x, "y": y, "hue": hue}).dropna()
    xs, ys = frame["x"].tolist(), frame["y"].tolist()
    x_edges, y_edges = joint_bin_edges(xs, ys, bins=bins, binwidth=binwidth,
                                       binrange=binrange, discrete=discrete)
    coords = {}
    for axis, is_cat in zip(["x", "y"], discrete_axes(xs, ys)):
        values = frame[axis]
        if is_cat:
            order = categorical_order(values)
            values = values.map({level: i for i, level in enumerate(order)})
        coords[axis] = values.to_numpy(dtype=float)
    estimator = Histogram(stat="count")
    estimator.bin_kws = dict(bins=(np.asarray(x_edges), np.asarray(y_edges)))
    out = []
    for level in categorical_order(frame["hue"]):
        mask = (frame["hue"] == level).to_numpy()
        heights, (ex, ey) = estimator(coords["x"][mask], coords["y"][mask])
        i, j = np.unravel_index(int(np.argmax(heights)), heights.shape)
        x_center = float((ex[i] + ex[i + 1]) / 2)
        y_center = float((ey[j] + ey[j + 1]) / 2)
        out.append((level, x_center, y_center, int(heights[i, j])))
    return out
