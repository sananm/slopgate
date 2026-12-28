import types

import numpy as np
import xarray as xr

from xarray.backends.h5netcdf_ import H5NetCDFStore
from xarray.backends.netCDF4_ import NetCDF4DataStore, _force_native_endianness
from xarray.backends.netcdf4_readback_preview import raw_slice


def byteorder_changes(dataset):
    changes = {}
    for name, original in dataset.variables.items():
        try:
            native = _force_native_endianness(original.copy(deep=False))
        except NotImplementedError:
            continue
        before = original.dtype.str
        after = native.dtype.str
        if before != after:
            changes[name] = (before, after)
    return changes


def endian_refusals(dataset):
    refused = []
    for name, original in dataset.variables.items():
        hint = original.encoding.get("endian")
        try:
            _force_native_endianness(original.copy(deep=False))
        except NotImplementedError:
            refused.append((name, repr(hint)))
    return refused


def engine_readback(dataset, key):
    nc_store = types.SimpleNamespace(format="NETCDF4")
    h5_store = types.SimpleNamespace(format="NETCDF4")
    rows = []
    for name, original in dataset.variables.items():
        try:
            nc = NetCDF4DataStore.encode_variable(nc_store, original.copy(deep=False), name=name)
        except NotImplementedError:
            continue
        h5 = H5NetCDFStore.encode_variable(h5_store, original.copy(deep=False), name=name)
        nc_label = np.dtype(nc.dtype).str
        h5_label = np.dtype(h5.dtype).str
        if nc_label == h5_label:
            continue
        try:
            value = raw_slice(dataset, name, tuple(key))
        except IndexError:
            value = None
        rows.append((name, h5_label, nc_label, value))
    return rows
