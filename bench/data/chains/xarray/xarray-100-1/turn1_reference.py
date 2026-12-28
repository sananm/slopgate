from __future__ import annotations

from collections.abc import Callable, Mapping
from typing import Any

import numpy as np
import dask.array as da

from xarray.coding.common import lazy_elemwise_func
from xarray.namedarray.parallelcompat import (
    get_chunked_array_type,
    guess_chunkmanager,
)
from xarray.namedarray.pycompat import is_chunked_array


def plan_chunks(shape, dims, chunks, manager=None):
    shape = tuple(int(s) for s in shape)
    dims = tuple(dims)
    if len(dims) != len(shape):
        raise ValueError(f"dims {dims!r} do not match shape {shape!r}")
    unknown = [d for d in chunks if d not in dims]
    if unknown:
        raise ValueError(f"unknown dimensions in chunks: {unknown!r}")
    chunkmanager = guess_chunkmanager(manager)
    # -1 is the chunk-manager sentinel for "whole axis"
    per_axis = tuple(int(chunks.get(d, -1)) for d in dims)
    normalized = chunkmanager.normalize_chunks(per_axis, shape=shape)
    return tuple(tuple(int(c) for c in axis) for axis in normalized)


def rechunk_layout(data, chunks):
    if not is_chunked_array(data):
        return None
    try:
        chunkmanager = get_chunked_array_type(data)
    except TypeError:
        return None
    rechunked = chunkmanager.rechunk(data, tuple(chunks))
    layout = rechunked.chunks
    return tuple(tuple(int(c) for c in axis) for axis in layout)


def lazy_preview(array, func, dtype):
    lazy = lazy_elemwise_func(array, func, dtype)
    declared = np.dtype(lazy.dtype)
    stays_chunked = bool(is_chunked_array(lazy))
    if stays_chunked:
        chunkmanager = get_chunked_array_type(lazy)
        (values,) = chunkmanager.compute(lazy)
    else:
        values = np.asarray(lazy)
    values = np.asarray(values).astype(declared).ravel(order="C")
    return (stays_chunked, declared.name, values.tolist())
