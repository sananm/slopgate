import threading
import types

import numpy as np
import xarray as xr

from xarray.backends.netCDF4_ import NetCDF4ArrayWrapper, NetCDF4DataStore
from xarray.backends.netcdf4_hint_check import vlen_coercions


def raw_slice(dataset, name, key):
    original = dataset.variables[name]
    store = types.SimpleNamespace(format="NETCDF4")
    encoded = NetCDF4DataStore.encode_variable(store, original.copy(deep=False), name=name)
    stored = np.asarray(encoded.values)
    reader = types.SimpleNamespace(
        datastore=types.SimpleNamespace(is_remote=False, lock=threading.Lock()),
        get_array=lambda needs_lock=True: stored,
    )
    values = NetCDF4ArrayWrapper._getitem(reader, tuple(key))
    return np.asarray(values).tolist()


def unreadable_keys(dataset, key):
    store = types.SimpleNamespace(format="NETCDF4")
    failing = []
    for name, original in dataset.variables.items():
        encoded = NetCDF4DataStore.encode_variable(store, original.copy(deep=False), name=name)
        stored = np.asarray(encoded.values)
        reader = types.SimpleNamespace(
            datastore=types.SimpleNamespace(is_remote=False, lock=threading.Lock()),
            get_array=lambda needs_lock=True, arr=stored: arr,
        )
        try:
            NetCDF4ArrayWrapper._getitem(reader, tuple(key))
        except IndexError:
            failing.append(name)
    return failing


def coerced_heads(dataset):
    store = types.SimpleNamespace(format="NETCDF4")
    heads = {}
    for name, _ in vlen_coercions(dataset):
        original = dataset.variables[name]
        encoded = NetCDF4DataStore.encode_variable(store, original.copy(deep=False), name=name)
        stored = np.asarray(encoded.values)
        reader = types.SimpleNamespace(
            datastore=types.SimpleNamespace(is_remote=False, lock=threading.Lock()),
            get_array=lambda needs_lock=True, arr=stored: arr,
        )
        try:
            first = NetCDF4ArrayWrapper._getitem(reader, (0,) * stored.ndim)
        except IndexError:
            heads[name] = None
            continue
        heads[name] = np.asarray(first).item()
    return heads
