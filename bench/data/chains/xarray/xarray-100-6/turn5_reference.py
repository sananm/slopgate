from __future__ import annotations

from collections.abc import Hashable, Iterable

import numpy as np
import xarray as xr

from xarray.plot.dataarray_plot import _prepare_plot1d_data
from xarray.plot.legend_inference import line_roles
from xarray.plot.utils import _assert_valid_xy, _infer_xy_labels


def grid_axes(darray, x=None, y=None):
    xname, yname = _infer_xy_labels(darray=darray, x=x, y=y)
    xval = darray[xname]
    yval = darray[yname]
    if xval.ndim != 1 or yval.ndim != 1:
        raise ValueError("grid_axes only supports 1-D x and y coordinates")
    # 2-D plots put the y dimension on the rows of the value matrix
    dims = (yval.dims[0], xval.dims[0])
    zval = darray.transpose(*dims, transpose_coords=True)
    return (xname, yname, tuple(zval.dims))


def invalid_coords(darray, names, role="x"):
    seen = set()
    out = []
    for name in names:
        if name is None or name in seen:
            continue
        seen.add(name)
        try:
            _assert_valid_xy(darray, name, role)
        except ValueError as err:
            out.append((name, str(err)))
    return out


def point_layout(darray, x, hue=None, lines=False):
    _, _, _, huename, _ = line_roles(darray, x=x, hue=hue)
    coords_to_plot = {"x": x, "z": None, "hue": huename, "size": None}
    plts = _prepare_plot1d_data(
        darray, coords_to_plot, plotfunc_name="lines" if lines else None
    )
    out = []
    for role, arr in plts.items():
        out.append((role, arr.name, int(arr.size)))
    return out
