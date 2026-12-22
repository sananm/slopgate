import numbers

import numpy as np
from matplotlib.colors import to_rgb

from seaborn.distributions import _DistributionPlotter
from seaborn.external import husl


def iso_proportion_levels(density, levels=10, thresh=0.05):
    density = np.asarray(density, dtype=float)
    if thresh is None:
        thresh = 0
    if isinstance(levels, numbers.Number):
        isoprops = np.linspace(thresh, 1, levels)
    else:
        isoprops = np.asarray(levels, dtype=float)
        if isoprops.min() < 0 or isoprops.max() > 1:
            raise ValueError("levels must be in [0, 1]")
    draw = _DistributionPlotter._quantile_to_level(None, density, isoprops)
    return [float(v) for v in np.atleast_1d(draw)]


def histogram_color_limits(heights, thresh=0, pthresh=None, pmax=None):
    heights = np.asarray(heights, dtype=float)
    q2l = _DistributionPlotter._quantile_to_level
    if pthresh is not None:
        thresh = q2l(None, [heights], pthresh)
    vmin = 0.0
    if pmax is not None:
        vmax = q2l(None, [heights], pmax)
    else:
        vmax = np.max(heights)
    if thresh is not None:
        masked = np.ma.masked_less_equal(heights, thresh)
        visible = int(masked.count())
        thresh = float(thresh)
    else:
        visible = int(heights.size)
    return (thresh, vmin, float(vmax), visible)


def ramp_profile(color, n=5):
    cmap = _DistributionPlotter._cmap_from_color(None, color)
    positions = np.linspace(0, 1, n)
    samples = cmap(positions)
    profile = []
    for rgba in samples:
        r, g, b = to_rgb(rgba)
        _, s, l = husl.rgb_to_husl(r, g, b)
        profile.append((int(round(l)), int(round(s))))
    return profile
