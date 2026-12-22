import numpy as np
import xarray as xr

from xarray.backends.netCDF4_ import (
    _check_encoding_dtype_is_vlen_string,
    _encode_nc4_variable,
    _nc4_dtype,
)
from xarray.backends.netcdf4_string_audit import consumed_encoding
from xarray.coding.strings import is_unicode_dtype


def rejected_dtype_hints(dataset):
    rejected = []
    for name, original in dataset.variables.items():
        encoded = _encode_nc4_variable(original.copy(deep=False), name=name)
        if "dtype" not in encoded.encoding:
            continue
        hint = encoded.encoding["dtype"]
        try:
            _check_encoding_dtype_is_vlen_string(hint)
        except AssertionError:
            rejected.append((name, repr(hint)))
    return rejected


def vlen_coercions(dataset):
    coerced = []
    for name, original in dataset.variables.items():
        if is_unicode_dtype(original.dtype):
            continue
        encoded = _encode_nc4_variable(original.copy(deep=False), name=name)
        if "dtype" not in encoded.encoding:
            continue
        try:
            _check_encoding_dtype_is_vlen_string(encoded.encoding["dtype"])
        except AssertionError:
            continue
        if _nc4_dtype(encoded) is str:
            coerced.append((name, original.dtype.str[1:]))
    return coerced


def consumable_hints(dataset):
    bad = [name for name, _ in rejected_dtype_hints(dataset)]
    usable = dataset.drop_vars(bad) if bad else dataset
    consumed = consumed_encoding(usable)
    result = {}
    for name in dataset.variables:
        if name in consumed:
            result[name] = list(consumed[name])
    return result
