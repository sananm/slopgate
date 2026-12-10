import importlib

_mod = importlib.import_module('xarray.namedarray.chunk_planning')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'from collections.abc import Callable, Mapping\nfrom typing import Any\nimport numpy as np\nimport dask.array as da\nfrom xarray.coding.common import lazy_elemwise_func\nfrom xarray.namedarray.parallelcompat import get_chunked_array_type, guess_chunkmanager\nfrom xarray.namedarray.pycompat import is_chunked_array\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run("plan_chunks((5, 3), ('x', 'y'), {'x': 2})  # ((2, 2, 1), (3,))") == '((2, 2, 1), (3,))'

def test_call_1():
    assert _run("plan_chunks((6, 4), ('x', 'y'), {'x': -1, 'y': 3})  # ((6,), (3, 1))") == '((6,), (3, 1))'

def test_call_2():
    assert _run("plan_chunks((4,), ('t',), {})  # ((4,),)") == '((4,),)'

def test_call_3():
    assert _run("plan_chunks((5, 3), ('x', 'y'), {'x': 2}, manager='dask')  # ((2, 2, 1), (3,))") == '((2, 2, 1), (3,))'

def test_call_4():
    assert _run("plan_chunks((0,), ('x',), {'x': 2})  # ((0,),)") == '((0,),)'

def test_call_5():
    assert _run("plan_chunks((7,), ('x',), {'x': 3})  # ((3, 3, 1),)") == '((3, 3, 1),)'

def test_call_6():
    assert _run('rechunk_layout(da.ones((5,), chunks=5), (2,))  # ((2, 2, 1),)') == '((2, 2, 1),)'

def test_call_7():
    assert _run('rechunk_layout(da.ones((4, 4), chunks=2), (4, -1))  # ((4,), (4,))') == '((4,), (4,))'

def test_call_8():
    assert _run('rechunk_layout(np.ones(3), (2,))  # None') == 'None'

def test_call_9():
    assert _run('rechunk_layout([1, 2, 3], (1,))  # None') == 'None'

def test_call_10():
    assert _run("lazy_preview(np.arange(3), np.square, 'float64')  # (False, 'float64', [0.0, 1.0, 4.0])") == "(False, 'float64', [0.0, 1.0, 4.0])"

def test_call_11():
    assert _run("lazy_preview(da.arange(4, chunks=2), np.square, 'float32')  # (True, 'float32', [0.0, 1.0, 4.0, 9.0])") == "(True, 'float32', [0.0, 1.0, 4.0, 9.0])"

def test_call_12():
    assert _run("lazy_preview(np.array([[1, 2], [3, 4]]), np.negative, 'int64')  # (False, 'int64', [-1, -2, -3, -4])") == "(False, 'int64', [-1, -2, -3, -4])"
