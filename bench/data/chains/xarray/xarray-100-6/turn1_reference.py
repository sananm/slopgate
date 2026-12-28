from __future__ import annotations

from collections.abc import Hashable, Iterable

import numpy as np
import xarray as xr

from xarray.plot.dataarray_plot import _add_labels
from xarray.plot.utils import get_axis, label_from_attrs


def coord_labels(darray, extra="", skip=()):
    skipped = set(skip)
    out = []
    for dim in darray.dims:
        if dim in skipped:
            continue
        # darray[dim] falls back to a virtual range coordinate named after dim
        out.append((dim, label_from_attrs(darray[dim])))
    out.append((darray.name, label_from_attrs(darray, extra=extra)))
    return out


def figure_size(figsize=None, size=None, aspect=None):
    import matplotlib.pyplot as plt

    if figsize is None and size is None:
        if aspect is not None:
            # let the package raise its own validation error
            get_axis(aspect=aspect)
        return None
    ax = get_axis(figsize=figsize, size=size, aspect=aspect)
    try:
        width, height = ax.figure.get_size_inches()
    finally:
        plt.close(ax.figure)
    return (round(float(width), 2), round(float(height), 2))


def label_axes(darray, x, y=None, size=3.0):
    import matplotlib.pyplot as plt

    ax = get_axis(size=size)
    try:
        xplt = darray[x]
        yplt = darray if y is None else darray[y]
        _add_labels(True, (xplt, yplt, None), ("", "", ""), ax)
        result = (
            ax.get_xlabel(),
            ax.get_ylabel(),
            type(ax.xaxis.get_major_formatter()).__name__,
            type(ax.yaxis.get_major_formatter()).__name__,
        )
    finally:
        plt.close(ax.figure)
    return result
