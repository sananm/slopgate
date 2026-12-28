import importlib

_mod = importlib.import_module('xarray.namedarray.chunk_inspection')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'from collections.abc import Mapping\nfrom typing import Any\nfrom xarray.namedarray.chunk_planning import plan_chunks\nfrom xarray.namedarray.parallelcompat import get_chunked_array_type, list_chunkmanagers\nfrom xarray.namedarray.pycompat import is_chunked_array\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run("manager_layouts((10, 3), ('x', 'y'), {'x': 4})  # {'dask': ((4, 4, 2), (3,))}") == "{'dask': ((4, 4, 2), (3,))}"

def test_call_1():
    assert _run("manager_layouts((10,), ('x',), {'x': 20})  # {'dask': ((10,),)}") == "{'dask': ((10,),)}"

def test_call_2():
    assert _run("manager_layouts((0, 5), ('a', 'b'), {'a': 3, 'b': 2})  # {'dask': ((0,), (2, 2, 1))}") == "{'dask': ((0,), (2, 2, 1))}"

def test_call_3():
    assert _run("manager_layouts((), (), {})  # {'dask': ()}") == "{'dask': ()}"

def test_call_4():
    assert _run("sorted(manager_layouts((4,), ('x',), {'x': 2}))  # ['dask']") == "['dask']"

def test_call_5():
    assert _run("chunk_mismatch(__import__('dask.array', fromlist=['ones']).ones((10, 3), chunks=(4, 3)), ('x', 'y'), {'x': 4})  # {}") == '{}'

def test_call_6():
    assert _run("chunk_mismatch(__import__('dask.array', fromlist=['ones']).ones((10, 3), chunks=(4, 3)), ('x', 'y'), {})  # {'x': ((4, 4, 2), (10,))}") == "{'x': ((4, 4, 2), (10,))}"

def test_call_7():
    assert _run("chunk_mismatch(__import__('dask.array', fromlist=['ones']).ones((6, 4), chunks=(2, 2)), ('t', 'c'), {'t': 3, 'c': 4})  # {'t': ((2, 2, 2), (3, 3)), 'c': ((2, 2), (4,))}") == "{'t': ((2, 2, 2), (3, 3)), 'c': ((2, 2), (4,))}"

def test_call_8():
    assert _run("chunk_mismatch(__import__('numpy').ones((6, 4)), ('t', 'c'), {'t': 3})  # {'t': ((6,), (3, 3))}") == "{'t': ((6,), (3, 3))}"

def test_call_9():
    assert _run("block_bounds(__import__('dask.array', fromlist=['ones']).ones((10, 3), chunks=(4, 3)), ('x', 'y'))  # {'x': ((0, 4), (4, 8), (8, 10)), 'y': ((0, 3),)}") == "{'x': ((0, 4), (4, 8), (8, 10)), 'y': ((0, 3),)}"

def test_call_10():
    assert _run("block_bounds(__import__('numpy').zeros((2, 5)), ('a', 'b'))  # {'a': ((0, 2),), 'b': ((0, 5),)}") == "{'a': ((0, 2),), 'b': ((0, 5),)}"

def test_call_11():
    assert _run("block_bounds(__import__('dask.array', fromlist=['ones']).ones((0,), chunks=3), ('x',))  # {'x': ((0, 0),)}") == "{'x': ((0, 0),)}"
