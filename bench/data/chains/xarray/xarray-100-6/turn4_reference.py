from __future__ import annotations

from collections.abc import Hashable

import numpy as np
import xarray as xr

from xarray.plot.dataarray_plot import _infer_line_data, line
from xarray.plot.facetgrid import FacetGrid
from xarray.plot.legend_layout import legend_margin
from xarray.plot.utils import label_from_attrs


def line_roles(darray, x=None, y=None, hue=None):
    xplt, yplt, hueplt, huelabel = _infer_line_data(darray, x, y, hue)
    # when y is not given the values go on the y axis, otherwise on x
    data = yplt if y is None else xplt
    huename = None if hueplt is None else hueplt.name
    return (
        xplt.name,
        yplt.name,
        tuple(data.dims),
        huename,
        str(huelabel),
    )


def left_labels(darray, x, col=None, row=None, col_wrap=None, hue=None):
    import matplotlib.pyplot as plt

    g = FacetGrid(darray, col=col, row=row, col_wrap=col_wrap)
    try:
        g.map_dataarray_line(line, x=x, y=None, hue=hue, add_legend=False)
        left = g._left_axes
        if callable(left):
            left = left()
        out = []
        for ax in np.asarray(left).flat:
            out.append((str(ax.get_title()), str(ax.get_ylabel())))
    finally:
        plt.close(g.fig)
    return out


def legend_room(darray, x, hue=None, col=None, row=None, title=None):
    import matplotlib.pyplot as plt

    g = FacetGrid(darray, col=col, row=row)
    try:
        g.map_dataarray_line(line, x=x, y=None, hue=hue, add_legend=False)
        if g._hue_var is None:
            return None
        w0 = float(g.fig.get_figwidth())
        legend = g.fig.legend(
            handles=g._mappables[-1],
            labels=list(g._hue_var.to_numpy()),
            title=title if title is not None else label_from_attrs(g._hue_var),
            loc="center right",
        )
        g.figlegend = legend
        g._adjust_fig_for_guide(legend)
        renderer = g.fig.canvas.get_renderer()
        g.fig.draw(renderer)
        w1 = float(g.fig.get_figwidth())
        frac = legend.get_window_extent(renderer).width / g.fig.dpi / w1
        gap = round(float(1 - g.fig.subplotpars.right - frac), 2)
    finally:
        plt.close(g.fig)
    reference = legend_margin(darray, x, hue=hue, col=col, row=row)
    return (w1 > w0, gap, reference is not None and reference[3] == gap)
