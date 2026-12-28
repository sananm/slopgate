import numpy as np
import pandas as pd

from seaborn.bivariate_levels import iso_proportion_levels
from seaborn.distributions import _DistributionPlotter


def level_mass_fractions(density, levels=10, thresh=0.05):
    grid = np.asarray(density, dtype=float)
    values = iso_proportion_levels(grid, levels=levels, thresh=thresh)
    total = grid.sum()
    fractions = []
    for value in values:
        enclosed = grid[grid >= value].sum()
        fractions.append(round(float(enclosed / total), 4))
    return fractions


def layer_color_limits(layers, thresh=0, pthresh=None, pmax=None, common_norm=True, stat="count"):
    q2l = _DistributionPlotter._quantile_to_level
    items = [(level, np.asarray(h, dtype=float), n) for level, (h, n) in layers.items()]
    full_heights = [h for _, h, _ in items]
    total_obs = sum(n for _, _, n in items)
    if common_norm:
        if pthresh is not None:
            thresh = q2l(None, full_heights, pthresh)
        if pmax is not None:
            vmax = q2l(None, full_heights, pmax)
        else:
            vmax = max(map(np.max, full_heights))
    else:
        vmax = None
    out = []
    for level, heights, n in items:
        if stat != "count" and common_norm:
            heights = heights * (n / total_obs)
        if not common_norm and pmax is not None:
            vmax = q2l(None, heights, pmax)
        if not common_norm and pthresh:
            thresh = q2l(None, heights, pthresh)
        if thresh is not None:
            visible = int(np.ma.masked_less_equal(heights, thresh).count())
        else:
            visible = int(heights.size)
        out.append((
            level,
            None if thresh is None else float(thresh),
            None if vmax is None else float(vmax),
            visible,
        ))
    return out


def discrete_axes(x, y):
    if len(x) != len(y):
        raise ValueError("x and y must have the same length")
    frame = pd.DataFrame({"x": x, "y": y})
    plotter = _DistributionPlotter(data=frame, variables={"x": "x", "y": "y"})
    discrete_x, discrete_y = plotter._default_discrete()
    return (bool(discrete_x), bool(discrete_y))
