import numpy as np
import pandas as pd
from matplotlib.figure import Figure

from seaborn._statistics import Histogram
from seaborn.bivariate_hues import hue_legend_entries
from seaborn.distributions import _DistributionPlotter
from seaborn.utils import _get_transform_functions


def drawn_hue_layers(x, y, hue, palette=None, order=None):
    entries = hue_legend_entries(x, y, hue, palette=palette, order=order)
    frame = pd.DataFrame({"x": x, "y": y, "hue": hue})
    plotter = _DistributionPlotter(data=frame, variables={"x": "x", "y": "y", "hue": "hue"})
    plotter.map_hue(palette=palette, order=order)
    plotter._attach(Figure().add_subplot())
    swatches = dict(zip(plotter._hue_map.levels, entries))
    drawn = []
    for sub_vars, sub_data in plotter.iter_data("hue", from_comp_data=True):
        if sub_data.empty:
            continue
        drawn.append(swatches[sub_vars["hue"]])
    return drawn


def layer_norm_limits(x, y, hue, order=None, binwidth=None, binrange=None, discrete=None,
                      stat="count", thresh=0, pthresh=None, pmax=None, common_norm=True):
    entries = hue_legend_entries(x, y, hue, order=order)
    frame = pd.DataFrame({"x": x, "y": y, "hue": hue})
    plotter = _DistributionPlotter(data=frame, variables={"x": "x", "y": "y", "hue": "hue"})
    plotter.map_hue(order=order)
    plotter._attach(Figure().add_subplot())
    labels = {lvl: label for lvl, (label, _) in zip(plotter._hue_map.levels, entries)}
    if discrete is None:
        discrete = plotter._default_discrete()
    estimator = Histogram(stat=stat, binwidth=binwidth, binrange=binrange, discrete=discrete)
    all_data = plotter.comp_data.dropna()
    estimator.define_bin_params(all_data["x"], all_data["y"])
    full_heights = [estimator(d["x"], d["y"])[0] for _, d in plotter.iter_data(from_comp_data=True)]
    q2l = plotter._quantile_to_level
    if pthresh is not None and common_norm:
        thresh = q2l(full_heights, pthresh)
    if common_norm:
        vmax = q2l(full_heights, pmax) if pmax is not None else max(map(np.max, full_heights))
    else:
        vmax = None
    out = []
    for sub_vars, sub_data in plotter.iter_data("hue", from_comp_data=True):
        if sub_data.empty:
            continue
        heights, _ = estimator(sub_data["x"], sub_data["y"])
        if estimator.stat != "count" and common_norm:
            heights = heights * (len(sub_data) / len(all_data))
        if not common_norm and pmax is not None:
            vmax = q2l(heights, pmax)
        if not common_norm and pthresh:
            thresh = q2l(heights, pthresh)
        if thresh is not None:
            visible = int(np.ma.masked_less_equal(heights, thresh).count())
        else:
            visible = int(heights.size)
        out.append((
            labels[sub_vars["hue"]],
            None if thresh is None else float(thresh),
            None if vmax is None else float(vmax),
            visible,
        ))
    return out


def visible_cell_centers(x, y, hue, level, order=None, binwidth=None, binrange=None,
                         discrete=None, thresh=0, log_scale=None):
    entries = hue_legend_entries(x, y, hue, order=order)
    frame = pd.DataFrame({"x": x, "y": y, "hue": hue})
    plotter = _DistributionPlotter(data=frame, variables={"x": "x", "y": "y", "hue": "hue"})
    plotter.map_hue(order=order)
    ax = Figure().add_subplot()
    plotter._attach(ax, log_scale=log_scale)
    by_label = {label: lvl for lvl, (label, _) in zip(plotter._hue_map.levels, entries)}
    if level not in by_label:
        raise KeyError(level)
    if discrete is None:
        discrete = plotter._default_discrete()
    estimator = Histogram(stat="count", binwidth=binwidth, binrange=binrange, discrete=discrete)
    all_data = plotter.comp_data.dropna()
    estimator.define_bin_params(all_data["x"], all_data["y"])
    _, inv_x = _get_transform_functions(ax, "x")
    _, inv_y = _get_transform_functions(ax, "y")
    centers = []
    for sub_vars, sub_data in plotter.iter_data("hue", from_comp_data=True):
        if sub_data.empty or sub_vars["hue"] != by_label[level]:
            continue
        heights, (x_edges, y_edges) = estimator(sub_data["x"], sub_data["y"])
        x_edges = np.asarray(inv_x(x_edges), dtype=float)
        y_edges = np.asarray(inv_y(y_edges), dtype=float)
        if thresh is None:
            shown = np.ones(heights.shape, dtype=bool)
        else:
            shown = ~np.ma.getmaskarray(np.ma.masked_less_equal(heights, thresh))
        for j, row in enumerate(shown.T):
            for i, keep in enumerate(row):
                if keep:
                    centers.append((
                        float((x_edges[i] + x_edges[i + 1]) / 2),
                        float((y_edges[j] + y_edges[j + 1]) / 2),
                    ))
    return centers
