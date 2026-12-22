import numpy as np
import xarray as xr

from xarray.backends.netCDF4_ import _encode_nc4_variable, _nc4_dtype
from xarray.backends.netcdf4_write_plan import planned_layout


def string_storage(dataset):
    result = {}
    for name, original in dataset.variables.items():
        encoded = _encode_nc4_variable(original.copy(deep=False), name=name)
        try:
            dtype = _nc4_dtype(encoded)
        except ValueError:
            continue
        if dtype is str:
            result[name] = "vlen"
        elif np.dtype(dtype).kind == "S":
            result[name] = "char"
    return result


def consumed_encoding(dataset):
    result = {}
    for name, original in dataset.variables.items():
        before = set(original.encoding)
        encoded = _encode_nc4_variable(original.copy(deep=False), name=name)
        _nc4_dtype(encoded)
        gone = sorted(before - set(encoded.encoding))
        if gone:
            result[name] = gone
    return result


def classic_changes(dataset):
    modern = planned_layout(dataset, format="NETCDF4")
    classic = planned_layout(dataset, format="NETCDF4_CLASSIC")
    changes = []
    for (name, dims4, label4), (_, dims3, label3) in zip(modern, classic):
        if label4 == label3 and dims4 == dims3:
            continue
        extra = tuple(d for d in dims3 if d not in dims4)
        changes.append((name, label4, label3, extra))
    return changes
