import warnings

import numpy as np

from xarray.coding.times import (
    _NS_PER_TIME_DELTA,
    _check_higher_resolution,
    _netcdf_to_numpy_timeunit,
    _numbers_to_timedelta,
    decode_cf_timedelta,
)


def fitting_resolution(values, units: str) -> str:
    arr = np.array(values, copy=True)
    unit = _netcdf_to_numpy_timeunit(units)
    if _NS_PER_TIME_DELTA[unit] > _NS_PER_TIME_DELTA["s"]:
        arr = np.asarray(arr * np.int64(_NS_PER_TIME_DELTA[unit] / _NS_PER_TIME_DELTA["s"]))
        unit = "s"
    if arr.dtype.kind == "f" and unit != "ns":
        _, unit = _check_higher_resolution(arr.astype(np.float64, copy=True), unit)
    return str(unit)


def decode_timedelta_counts(values, units: str, time_unit: str = "ns") -> tuple:
    arr = np.asarray(values)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        decoded = decode_cf_timedelta(arr, units, time_unit=time_unit)
    flat = np.ravel(decoded)
    mask = np.isnat(flat)
    ints = flat.view("int64")
    counts = [None if m else int(i) for i, m in zip(ints, mask)]
    return (str(decoded.dtype), counts)


def missing_timedelta_positions(values, units: str) -> list:
    arr = np.ravel(np.asarray(values))
    if arr.size == 0:
        return []
    unit = _netcdf_to_numpy_timeunit(units)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        converted = _numbers_to_timedelta(arr, unit, "s", "timedeltas")
    mask = np.isnat(np.ravel(converted))
    return [int(i) for i in np.flatnonzero(mask)]
