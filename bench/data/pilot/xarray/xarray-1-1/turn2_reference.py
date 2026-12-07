import numpy as np

from xarray.coding.timedelta_resolution import decode_timedelta_counts
from xarray.namedarray.pycompat import to_numpy


def nested_timedelta_counts(data, units: str, time_unit: str = "ns") -> tuple:
    # to_numpy may hand back the caller's own buffer (ndarray / DataArray),
    # and the decoder refines float resolution in place -> copy first.
    arr = np.array(to_numpy(data), copy=True)
    dtype_str, flat = decode_timedelta_counts(arr, units, time_unit)
    if len(flat) != arr.size:
        raise ValueError("decoded size does not match input size")
    holder = np.empty(len(flat), dtype=object)
    for i, value in enumerate(flat):
        holder[i] = value
    nested = holder.reshape(arr.shape).tolist()
    return (dtype_str, nested)


def durations_in_seconds(data, units: str, time_unit: str = "ns") -> list:
    arr = np.array(to_numpy(data), copy=True)
    dtype_str, flat = decode_timedelta_counts(arr, units, time_unit)
    unit, _ = np.datetime_data(np.dtype(dtype_str))
    per_second = int(np.timedelta64(1, "s") // np.timedelta64(1, unit))
    out = []
    for count in flat:
        out.append(None if count is None else count / per_second)
    return out


def aligned_duration_mismatches(a, units_a: str, b, units_b: str) -> list:
    arr_a = np.array(to_numpy(a), copy=True)
    arr_b = np.array(to_numpy(b), copy=True)
    if arr_a.shape != arr_b.shape:
        raise ValueError(f"shape mismatch: {arr_a.shape} vs {arr_b.shape}")
    dt_a, flat_a = decode_timedelta_counts(arr_a, units_a, "s")
    dt_b, flat_b = decode_timedelta_counts(arr_b, units_b, "s")
    step_a = np.timedelta64(1, np.datetime_data(np.dtype(dt_a))[0])
    step_b = np.timedelta64(1, np.datetime_data(np.dtype(dt_b))[0])
    finest = step_a if step_a <= step_b else step_b
    scale_a = int(step_a // finest)
    scale_b = int(step_b // finest)
    mismatches = []
    for i, (x, y) in enumerate(zip(flat_a, flat_b)):
        xs = None if x is None else x * scale_a
        ys = None if y is None else y * scale_b
        if xs != ys:
            mismatches.append(i)
    return mismatches
