from __future__ import annotations

from collections.abc import Hashable

import numpy as np
import xarray as xr

from xarray.plot.dataarray_plot import line
from xarray.plot.facet_labels import facet_legend
from xarray.plot.facetgrid import FacetGrid


def facet_figsize(darray, col=None, row=None, col_wrap=None, size=3.0, aspect=1.0):
    import matplotlib.pyplot as plt

    g = FacetGrid(darray, col=col, row=row, col_wrap=col_wrap, size=size, aspect=aspect)
    try:
        width, height = g.fig.get_size_inches()
        nrow, ncol = g.name_dicts.shape
        # None is the grid's sentinel for padding slots
        empty = sum(1 for d in g.name_dicts.flat if d is None)
    finally:
        plt.close(g.fig)
    return (int(nrow), int(ncol), round(float(width), 2), round(float(height), 2), int(empty))


def legend_margin(darray, x, hue=None, col=None, row=None):
    import matplotlib.pyplot as plt

    g = FacetGrid(darray, col=col, row=row)
    try:
        g.map_dataarray_line(line, x=x, y=None, hue=hue, add_legend=False)
        if g._hue_var is None:
            return None
        w0, h0 = (float(v) for v in g.fig.get_size_inches())
        g.add_legend()
        renderer = g.fig.canvas.get_renderer()
        g.fig.draw(renderer)
        w1 = float(g.fig.get_figwidth())
        legend_frac = g.figlegend.get_window_extent(renderer).width / g.fig.dpi / w1
        gap = 1 - g.fig.subplotpars.right - legend_frac
        result = (round(w0, 2), round(h0, 2), w1 > w0, round(float(gap), 2))
    finally:
        plt.close(g.fig)
    return result


def legend_text(darray, x, hue=None, col=None, row=None, label=None):
    import matplotlib.pyplot as plt

    g = FacetGrid(darray, col=col, row=row)
    try:
        g.map_dataarray_line(line, x=x, y=None, hue=hue, add_legend=False)
        if g._hue_var is None:
            return None
        g.add_legend(label=label)
        title = g.figlegend.get_title().get_text()
        entries = [str(t.get_text()) for t in g.figlegend.get_texts()]
    finally:
        plt.close(g.fig)
    reference = facet_legend(darray, x, hue=hue, col=col, row=row)
    return (title, entries, reference == (title, entries))
