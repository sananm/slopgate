from __future__ import annotations

import warnings

from xarray.coding.times import _unpack_netcdf_time_units
from xarray.coding.variables import _is_time_like
from xarray.namedarray.chunked_durations import split_time_units


def classify_time_units(units):
    result = []
    for value in units:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            kind = _is_time_like(value)
        if kind in ("datetime", "timedelta"):
            result.append(str(kind))
        else:
            result.append("other")
    return result


def reference_groups(units):
    selected = []
    for text in units:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            kind = _is_time_like(text)
        if kind == "datetime":
            selected.append(text)
    groups = {}
    for delta, ref in split_time_units(selected):
        groups.setdefault(str(ref), []).append(str(delta))
    return groups


def padded_references(units):
    result = []
    for text in units:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            kind = _is_time_like(text)
        if kind != "datetime":
            continue
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            delta, ref = _unpack_netcdf_time_units(text)
        padded = any("Ambiguous reference date" in str(w.message) for w in caught)
        result.append((str(delta), str(ref), bool(padded)))
    return result
