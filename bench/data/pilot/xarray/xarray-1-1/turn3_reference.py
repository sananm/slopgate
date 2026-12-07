import warnings

import numpy as np
from pandas.errors import OutOfBoundsTimedelta

from xarray.coding.timedelta_inspection import aligned_duration_mismatches
from xarray.coding.times import (
    _check_timedelta_range,
    _decode_to_timedelta,
    _netcdf_to_numpy_timeunit,
    _unpack_netcdf_time_units,
)
from xarray.namedarray.pycompat import to_numpy


def split_duration_units(units: str) -> tuple:
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        try:
            delta_units, ref_date = _unpack_netcdf_time_units(units)
        except ValueError:
            delta_units, ref_date = units.strip(), None
    try:
        code = _netcdf_to_numpy_timeunit(delta_units)
    except KeyError as err:
        raise ValueError(f"unknown duration units: {delta_units!r}") from err
    return (code, ref_date)


def duration_value_status(values, units: str) -> list:
    code, _ = split_duration_units(units)
    flat = np.array(to_numpy(values), copy=True).reshape(-1)
    status = []
    for i in range(flat.size):
        value = flat[i]
        try:
            delta = _decode_to_timedelta(value, code)
            if np.isnat(delta):
                status.append("nat")
                continue
            _check_timedelta_range(value, code, "s")
        except (OutOfBoundsTimedelta, OverflowError):
            status.append("overflow")
            continue
        status.append("ok")
    return status


def overflow_tolerant_mismatches(a, units_a: str, b, units_b: str) -> list:
    arr_a = np.array(to_numpy(a), copy=True)
    arr_b = np.array(to_numpy(b), copy=True)
    if arr_a.shape != arr_b.shape:
        raise ValueError(f"shape mismatch: {arr_a.shape} vs {arr_b.shape}")
    bare = []
    for units in (units_a, units_b):
        try:
            bare.append(_unpack_netcdf_time_units(units)[0])
        except ValueError:
            bare.append(units.strip())
    status_a = duration_value_status(arr_a, units_a)
    status_b = duration_value_status(arr_b, units_b)
    bad = [
        i
        for i, (sa, sb) in enumerate(zip(status_a, status_b))
        if sa == "overflow" or sb == "overflow"
    ]
    flat_a = arr_a.reshape(-1)
    flat_b = arr_b.reshape(-1)
    for i in bad:
        flat_a[i] = 0
        flat_b[i] = 0
    found = aligned_duration_mismatches(arr_a, bare[0], arr_b, bare[1])
    return sorted(set(found) | set(bad))
