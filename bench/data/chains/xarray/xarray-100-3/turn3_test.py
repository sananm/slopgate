import importlib

_mod = importlib.import_module('xarray.core.comparison_masks')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'import xarray as xr\nfrom xarray.core._typed_ops import DatasetOpsMixin\nfrom xarray.core.attr_propagation import equality_mask\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run("inequality_mask({'a': [1, 2, 3]}, {'a': [2, 5, 3]}, [0, 1, 2], [1, 2, 3])  # ([1, 2], {'a': [False, True]})") == "([1, 2], {'a': [False, True]})"

def test_call_1():
    assert _run("inequality_mask({'a': [1, 2, 3]}, {'a': [2, 5, 3]}, [0, 1, 2], [1, 2, 3], join='outer')  # ([0, 1, 2, 3], {'a': [True, False, True, True]})") == "([0, 1, 2, 3], {'a': [True, False, True, True]})"

def test_call_2():
    assert _run("inequality_mask({'a': [1, 2], 'b': [3, 4]}, {'c': [1, 2], 'a': [1, 0]}, [0, 1], [0, 1], join='outer')  # ([0, 1], {'a': [False, True], 'b': [True, True], 'c': [True, True]})") == "([0, 1], {'a': [False, True], 'b': [True, True], 'c': [True, True]})"

def test_call_3():
    assert _run("inequality_mask({'a': [1, 2], 'b': [3, 4]}, {'c': [1, 2], 'a': [1, 0]}, [0, 1], [0, 1], join='right')  # ([0, 1], {'a': [False, True], 'c': [True, True]})") == "([0, 1], {'a': [False, True], 'c': [True, True]})"

def test_call_4():
    assert _run("inequality_mask({'a': [1.0]}, {'a': [1.0]}, [0], [1], join='exact')  # 'ValueError'") == "'ValueError'"

def test_call_5():
    assert _run("inequality_mask({'a': [1.0]}, {'a': [1.0]}, [0], [1])  # ([], {'a': []})") == "([], {'a': []})"

def test_call_6():
    assert _run("mask_complement_summary({'a': [1, 2, 3]}, {'a': [2, 5, 3]}, [0, 1, 2], [1, 2, 3], join='outer')  # {'a': (1, 3, True)}") == "{'a': (1, 3, True)}"

def test_call_7():
    assert _run("mask_complement_summary({'a': [1, 2], 'b': [3, 4]}, {'c': [1, 2], 'a': [1, 0]}, [0, 1], [0, 1], join='left')  # {'a': (1, 1, True), 'b': (0, 2, True)}") == "{'a': (1, 1, True), 'b': (0, 2, True)}"

def test_call_8():
    assert _run("mask_complement_summary({'a': [float('nan'), 2.0]}, {'a': [float('nan'), 2.0]}, [0, 1], [0, 1])  # {'a': (1, 1, True)}") == "{'a': (1, 1, True)}"

def test_call_9():
    assert _run("mask_complement_summary({'a': [1.0]}, {'a': [1.0]}, [0], [1], join='exact')  # 'ValueError'") == "'ValueError'"

def test_call_10():
    assert _run("mismatch_positions({'a': [1, 2, 3]}, {'a': [2, 5, 3]}, [0, 1, 2], [1, 2, 3], join='outer')  # [('a', 0, 'missing'), ('a', 2, 'differs'), ('a', 3, 'missing')]") == "[('a', 0, 'missing'), ('a', 2, 'differs'), ('a', 3, 'missing')]"

def test_call_11():
    assert _run("mismatch_positions({'a': [1, 2], 'b': [3, 4]}, {'c': [1, 2], 'a': [1, 0]}, [0, 1], [0, 1], join='outer')  # [('a', 1, 'differs'), ('b', 0, 'missing'), ('b', 1, 'missing'), ('c', 0, 'missing'), ('c', 1, 'missing')]") == "[('a', 1, 'differs'), ('b', 0, 'missing'), ('b', 1, 'missing'), ('c', 0, 'missing'), ('c', 1, 'missing')]"

def test_call_12():
    assert _run("mismatch_positions({'a': [float('nan'), 1.0]}, {'a': [float('nan'), 1.0]}, [0, 1], [0, 1])  # [('a', 0, 'differs')]") == "[('a', 0, 'differs')]"

def test_call_13():
    assert _run("mismatch_positions({'a': [1.0, 2.0]}, {'b': [1.0, 2.0]}, [0, 1], [0, 1])  # []") == '[]'
