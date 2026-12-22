from __future__ import annotations

import numpy as np
import dask.array as da

from xarray.coding.times import (
    _eagerly_encode_cf_datetime,
    _lazily_encode_cf_datetime,
    encode_cf_datetime,
)
from xarray.namedarray.chunk_inspection import chunk_mismatch
from xarray.namedarray.parallelcompat import get_chunked_array_type
from xarray.namedarray.pycompat import is_chunked_array


def encode_time_chunks(values, dim, chunk, target):
    dates = np.array(values, dtype="datetime64[ns]")
    if chunk is not None:
        dates = da.from_array(dates, chunks=(int(chunk),))
    # chunked input -> lazy path (epoch-based default units); numpy -> eager path (inferred units)
    num, units, calendar = encode_cf_datetime(dates)
    mismatch = chunk_mismatch(num, (dim,), {dim: int(target)})
    if is_chunked_array(num):
        (num,) = get_chunked_array_type(num).compute(num)
    numbers = [int(v) for v in np.asarray(num).ravel().tolist()]
    return (units, calendar, numbers, mismatch)


def eager_lazy_agreement(values, chunk, units=None):
    dates = np.array(values, dtype="datetime64[ns]")
    eager_num, eager_units, calendar = _eagerly_encode_cf_datetime(dates, units)
    eager_num = np.asarray(eager_num)
    lazy = da.from_array(dates, chunks=(int(chunk),))
    # lazy path requires units and dtype to be prescribed together
    lazy_num, lazy_units, lazy_cal = encode_cf_datetime(
        lazy, eager_units, calendar, eager_num.dtype
    )
    (computed,) = get_chunked_array_type(lazy_num).compute(lazy_num)
    computed = np.asarray(computed)
    same = (
        lazy_units == eager_units
        and lazy_cal == calendar
        and computed.dtype == eager_num.dtype
        and bool(np.array_equal(computed, eager_num))
    )
    return (eager_units, calendar, bool(same))


def default_chunked_units(codes, chunk):
    result = {}
    for code in codes:
        arr = np.array(["2000-01-01", "2000-01-02"], dtype=f"datetime64[{code}]")
        lazy = da.from_array(arr, chunks=(int(chunk),))
        num, units, calendar = _lazily_encode_cf_datetime(lazy)
        (computed,) = get_chunked_array_type(num).compute(num)
        first = int(np.asarray(computed).ravel()[0])
        result[code] = (units, np.dtype(num.dtype).name, first)
    return result
