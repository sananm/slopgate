from __future__ import annotations

import re
import warnings

import numpy as np
import dask.array as da

from xarray.coding.times import (
    _ensure_padded_year,
    _lazily_encode_cf_timedelta,
    _numpy_dtype_to_netcdf_timeunit,
)
from xarray.namedarray.chunked_times import encode_time_chunks
from xarray.namedarray.parallelcompat import get_chunked_array_type


def encode_duration_chunks(seconds, code, chunk):
    base = np.array([int(s) for s in seconds], dtype="timedelta64[s]")
    arr = base.astype(f"timedelta64[{code}]")
    lazy = da.from_array(arr, chunks=(int(chunk),))
    # lazy defaults: units are the dtype's own resolution (no inference), dtype int64
    num, units = _lazily_encode_cf_timedelta(lazy)
    assert units == _numpy_dtype_to_netcdf_timeunit(arr.dtype)
    (computed,) = get_chunked_array_type(num).compute(num)
    computed = np.asarray(computed)
    numbers = [int(v) for v in computed.ravel().tolist()]
    return (str(units), np.dtype(num.dtype).name, numbers)


def describe_time_encoding(values, chunk, target):
    units, _calendar, numbers, mismatch = encode_time_chunks(
        values, "time", chunk, target
    )
    matches = re.match(r"(.+) since (.+)", units)
    if not matches:
        raise ValueError(f"invalid time units: {units}")
    delta, ref = (s.strip() for s in matches.groups())
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        ref = _ensure_padded_year(ref)
    ref_date = re.split(r"[ T]", ref, maxsplit=1)[0]
    return (str(delta), ref_date, [int(n) for n in numbers], bool(mismatch))


def split_time_units(units):
    result = []
    for text in units:
        matches = re.match(r"(.+) since (.+)", text)
        if not matches:
            raise ValueError(f"invalid time units: {text}")
        delta, ref = (s.strip() for s in matches.groups())
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            ref = _ensure_padded_year(ref)
        result.append((delta, ref))
    return result
