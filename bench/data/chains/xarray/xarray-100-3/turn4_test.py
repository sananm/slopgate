import importlib

_mod = importlib.import_module('xarray.core.comparison_nan_audit')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'import xarray as xr\nfrom xarray.core._typed_ops import DatasetOpsMixin\nfrom xarray.core.comparison_masks import inequality_mask\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run("nan_split_mask({'a': [1, 2, 3]}, {'a': [1, 5, float('nan')]}, [0, 1, 2], [0, 1, 2])  # {'a': ([2], [1])}") == "{'a': ([2], [1])}"

def test_call_1():
    assert _run("nan_split_mask({'a': [1, 2], 'b': [4, 4]}, {'a': [1, 3], 'c': [7, 7]}, [0, 1], [1, 2], join='outer')  # {'a': ([0, 2], [1]), 'b': ([0, 1, 2], []), 'c': ([0, 1, 2], [])}") == "{'a': ([0, 2], [1]), 'b': ([0, 1, 2], []), 'c': ([0, 1, 2], [])}"

def test_call_2():
    assert _run("nan_split_mask({'a': [1, 2]}, {'a': [1, 2]}, [0, 1], [0, 2], join='exact')  # 'ValueError'") == "'ValueError'"

def test_call_3():
    assert _run("nan_split_mask({'a': [1, 2], 'b': [1, 1]}, {'a': [2, 2]}, [0, 1], [0, 1])  # {'a': ([], [0])}") == "{'a': ([], [0])}"

def test_call_4():
    assert _run("nan_split_mask({'a': [1, 2]}, {'b': [1, 2]}, [0, 1], [0, 1], join='left')  # {'a': ([0, 1], [])}") == "{'a': ([0, 1], [])}"

def test_call_5():
    assert _run("tolerance_disagreements({'a': [1.0, 2.0, 3.0]}, {'a': [1.05, 2.5, float('nan')]}, [0, 1, 2], [0, 1, 2], tol=0.1)  # [('a', 0, True, False), ('a', 2, True, False)]") == "[('a', 0, True, False), ('a', 2, True, False)]"

def test_call_6():
    assert _run("tolerance_disagreements({'a': [1, 2]}, {'b': [1, 2]}, [0, 1], [0, 1], join='outer')  # [('a', 0, True, False), ('a', 1, True, False), ('b', 0, True, False), ('b', 1, True, False)]") == "[('a', 0, True, False), ('a', 1, True, False), ('b', 0, True, False), ('b', 1, True, False)]"

def test_call_7():
    assert _run("tolerance_disagreements({'a': [1, 1]}, {'a': [1, 2]}, [0, 1], [0, 1], tol=-1.0)  # [('a', 0, False, True)]") == "[('a', 0, False, True)]"

def test_call_8():
    assert _run("tolerance_disagreements({'a': [1, 2]}, {'a': [1]}, [0, 1], [0, 1])  # 'ValueError'") == "'ValueError'"

def test_call_9():
    assert _run("missing_sides({'a': [float('nan'), 1, 2]}, {'a': [float('nan'), float('nan'), 2]}, [0, 1, 2], [0, 1, 2])  # {'a': ['both', 'rhs', 'none']}") == "{'a': ['both', 'rhs', 'none']}"

def test_call_10():
    assert _run("missing_sides({'a': [1, 2], 'b': [5, float('nan')]}, {'a': [3, 4], 'c': [6, 7]}, [0, 1], [1, 2], join='outer')  # {'a': ['rhs', 'none', 'lhs'], 'b': ['rhs', 'both', 'both'], 'c': ['both', 'lhs', 'lhs']}") == "{'a': ['rhs', 'none', 'lhs'], 'b': ['rhs', 'both', 'both'], 'c': ['both', 'lhs', 'lhs']}"

def test_call_11():
    assert _run("missing_sides({'a': [1, 2], 'b': [3, 4]}, {'a': [5, 6], 'c': [7, 8]}, [0, 1], [1, 2], join='right')  # {'a': ['none', 'lhs'], 'c': ['lhs', 'lhs']}") == "{'a': ['none', 'lhs'], 'c': ['lhs', 'lhs']}"

def test_call_12():
    assert _run("missing_sides({'a': [1], 'b': [2]}, {'c': [3]}, [0], [0], join='exact')  # {}") == '{}'

def test_call_13():
    assert _run("missing_sides({'a': [1, 2]}, {'a': [1, 2, 3]}, [0, 1], [0, 1])  # 'ValueError'") == "'ValueError'"
