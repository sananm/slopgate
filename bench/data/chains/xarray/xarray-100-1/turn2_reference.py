from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from xarray.namedarray.chunk_planning import plan_chunks
from xarray.namedarray.parallelcompat import (
    get_chunked_array_type,
    list_chunkmanagers,
)
from xarray.namedarray.pycompat import is_chunked_array


def manager_layouts(shape, dims, chunks):
    shape = tuple(int(s) for s in shape)
    dims = tuple(dims)
    result = {}
    for name, chunkmanager in list_chunkmanagers().items():
        # pass the instance so plan_chunks' guess_chunkmanager passes it through
        layout = plan_chunks(shape, dims, chunks, manager=chunkmanager)
        result[str(name)] = tuple(tuple(int(c) for c in axis) for axis in layout)
    return result


def chunk_mismatch(data, dims, chunks):
    dims = tuple(dims)
    shape = tuple(int(s) for s in data.shape)
    if is_chunked_array(data):
        chunkmanager = get_chunked_array_type(data)
        current = chunkmanager.chunks(data)
    else:
        current = tuple((s,) for s in shape)
    current = tuple(tuple(int(c) for c in axis) for axis in current)
    # omitted dims become the -1 "whole axis" sentinel inside plan_chunks
    planned = plan_chunks(shape, dims, chunks)
    diff = {}
    for dim, cur, plan in zip(dims, current, planned):
        if cur != plan:
            diff[dim] = (cur, plan)
    return diff


def block_bounds(data, dims):
    dims = tuple(dims)
    if len(dims) != data.ndim:
        raise ValueError(f"dims {dims!r} do not match ndim {data.ndim}")
    if is_chunked_array(data):
        chunkmanager = get_chunked_array_type(data)
        layout = chunkmanager.chunks(data)
    else:
        layout = tuple((int(s),) for s in data.shape)
    result = {}
    for dim, axis in zip(dims, layout):
        start = 0
        spans = []
        for size in axis:
            stop = start + int(size)
            spans.append((start, stop))
            start = stop
        result[dim] = tuple(spans)
    return result
