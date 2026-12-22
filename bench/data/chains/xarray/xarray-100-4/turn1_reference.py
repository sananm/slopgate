import types

import numpy as np
import xarray as xr

from xarray.backends.netCDF4_ import NetCDF4DataStore, _get_datatype


def planned_layout(dataset, format="NETCDF4"):
    store = types.SimpleNamespace(format=format)
    result = []
    for name, original in dataset.variables.items():
        var = original.copy(deep=False)
        encoded = NetCDF4DataStore.encode_variable(store, var, name=name)
        dtype = _get_datatype(encoded, nc_format=format, raise_on_invalid_encoding=False)
        if dtype is str:
            label = "str"
        else:
            label = np.dtype(dtype).str[1:]
        result.append((name, tuple(encoded.dims), label))
    return result


def char_dimensions(dataset, format="NETCDF4"):
    store = types.SimpleNamespace(format=format)
    found = {}
    for name, original in dataset.variables.items():
        var = original.copy(deep=False)
        encoded = NetCDF4DataStore.encode_variable(store, var, name=name)
        extra = tuple(encoded.dims)[len(original.dims):]
        for offset, dim in enumerate(extra):
            size = int(encoded.shape[len(original.dims) + offset])
            if dim in found and found[dim] != size:
                raise ValueError(
                    f"dimension {dim!r} would be created with lengths {found[dim]} and {size}"
                )
            found[dim] = size
    return {dim: found[dim] for dim in sorted(found)}


def unwritable_variables(dataset, format="NETCDF4"):
    store = types.SimpleNamespace(format=format)
    failures = []
    for name, original in dataset.variables.items():
        var = original.copy(deep=False)
        try:
            encoded = NetCDF4DataStore.encode_variable(store, var, name=name)
            _get_datatype(encoded, nc_format=format, raise_on_invalid_encoding=True)
        except (ValueError, NotImplementedError) as err:
            failures.append((name, type(err).__name__))
    return failures
