from __future__ import annotations

from collections.abc import Hashable

import numpy as np
import xarray as xr

from xarray.plot.axis_labels import label_axes
from xarray.plot.dataarray_plot import line
from xarray.plot.facetgrid import FacetGrid


def facet_line_labels(darray, x, col=None, row=None, col_wrap=None, hue=None):
    import matplotlib.pyplot as plt

    g = FacetGrid(darray, col=col, row=row, col_wrap=col_wrap)
    try:
        g.map_dataarray_line(line, x=x, y=None, hue=hue, add_legend=False)
        out = []
        for ax, d in zip(g.axs.flat, g.name_dicts.flat):
            # None marks the padding panels the grid hides
            if d is None:
                continue
            out.append((ax.get_title(), ax.get_xlabel(), ax.get_ylabel()))
    finally:
        plt.close(g.fig)
    return out


def facet_legend(darray, x, hue=None, col=None, row=None):
    import matplotlib.pyplot as plt

    g = FacetGrid(darray, col=col, row=row)
    try:
        g.map_dataarray_line(line, x=x, y=None, hue=hue, add_legend=True)
        legend = g.figlegend
        if legend is None:
            return None
        title = legend.get_title().get_text()
        entries = [str(t.get_text()) for t in legend.get_texts()]
    finally:
        plt.close(g.fig)
    return (title, entries)


def panel_titles(darray, x, col):
    import matplotlib.pyplot as plt

    g = FacetGrid(darray, col=col)
    try:
        g.map_dataarray_line(line, x=x, y=None, hue=None, add_legend=False)
        facet = [
            ax.get_title()
            for ax, d in zip(g.axs.flat, g.name_dicts.flat)
            if d is not None
        ]
    finally:
        plt.close(g.fig)
    out = []
    for i, ftitle in enumerate(facet):
        panel = darray.isel({col: i})
        xlabel, _, xfmt, _ = label_axes(panel, x)
        out.append((ftitle, panel._title_for_slice(), xlabel, xfmt))
    return out
