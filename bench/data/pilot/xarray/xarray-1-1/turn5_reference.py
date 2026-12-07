import numpy as np
import pandas as pd

from xarray.coding.duration_scaling import rescaled_counts
from xarray.coding.duration_screening import split_duration_units
from xarray.coding.times import (
    _infer_needed_units_numpy,
    _numpy_to_netcdf_timeunit,
    _unit_timedelta_numpy,
)


def canonical_units(units: str) -> str:
    code, ref_date = split_duration_units(units)
    name = _numpy_to_netcdf_timeunit(code)
    if ref_date is None:
        return name
    return f"{name} since {ref_date}"


def coarsest_whole_unit(values, units: str) -> str:
    code, _ = split_duration_units(units)
    fallback = _numpy_to_netcdf_timeunit(code)
    ns_counts = rescaled_counts(values, units, "nanoseconds")
    present = [c for c in ns_counts if c is not None]
    if not present:
        return fallback
    one_ns = np.timedelta64(1, "ns")
    for candidate in ("D", "h", "m", "s", "ms", "us", "ns"):
        name = _numpy_to_netcdf_timeunit(candidate)
        step = int(_unit_timedelta_numpy(name) // one_ns)
        if all(c % step == 0 for c in present):
            return name
    return "nanoseconds"


def rebased_counts(values, units: str, reference: str) -> tuple:
    _, old_ref = split_duration_units(units)
    if old_ref is None:
        raise ValueError(f"{units!r} has no reference date")
    old = pd.Timestamp(old_ref)
    new = pd.Timestamp(reference)
    needed = _infer_needed_units_numpy(new, units)
    step = _unit_timedelta_numpy(needed)
    gap = (old - new).to_timedelta64()
    if gap % step != np.timedelta64(0, "ns"):
        raise ValueError(f"reference shift is not whole in {needed!r}")
    shift = int(gap // step)
    counts = rescaled_counts(values, units, needed)
    out = [None if c is None else c + shift for c in counts]
    return (needed, out)
