import warnings

import numpy as np

from xarray.coding.duration_screening import duration_value_status
from xarray.coding.times import _unit_timedelta_numpy, _unpack_netcdf_time_units
from xarray.namedarray.pycompat import to_numpy


def unit_step_seconds(units: str) -> float:
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        try:
            bare, _ = _unpack_netcdf_time_units(units)
        except ValueError:
            bare = units.strip()
    try:
        step = _unit_timedelta_numpy(bare)
    except KeyError as err:
        raise ValueError(f"unknown duration units: {bare!r}") from err
    return float(step / np.timedelta64(1, "s"))


def screened_seconds(values, units: str) -> tuple:
    arr = np.array(to_numpy(values), copy=True)
    status = duration_value_status(arr, units)
    if not status:
        return ([], [])
    step = unit_step_seconds(units)
    flat = arr.reshape(-1)
    seconds = []
    overflow = []
    for i, label in enumerate(status):
        if label == "ok":
            seconds.append(float(flat[i]) * step)
        else:
            seconds.append(None)
            if label == "overflow":
                overflow.append(i)
    return (seconds, overflow)


def rescaled_counts(values, units: str, target_units: str) -> list:
    steps = []
    for u in (units, target_units):
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            try:
                bare, _ = _unpack_netcdf_time_units(u)
            except ValueError:
                bare = u.strip()
        try:
            steps.append(_unit_timedelta_numpy(bare))
        except KeyError as err:
            raise ValueError(f"unknown duration units: {bare!r}") from err
    src, tgt = steps
    if src % tgt != np.timedelta64(0, "ns"):
        raise ValueError(f"{units!r} is not a whole multiple of {target_units!r}")
    factor = int(src // tgt)
    arr = np.array(to_numpy(values), copy=True)
    status = duration_value_status(arr, units)
    flat = arr.reshape(-1)
    out = []
    for i, label in enumerate(status):
        if label != "ok":
            out.append(None)
            continue
        value = flat[i]
        if value.dtype.kind == "f":
            scaled = float(value) * factor
            if not scaled.is_integer():
                raise ValueError(f"element {i} is fractional in {target_units!r}")
            out.append(int(scaled))
        else:
            out.append(int(value) * factor)
    return out
