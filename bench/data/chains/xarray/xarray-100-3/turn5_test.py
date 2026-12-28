import importlib

_mod = importlib.import_module('xarray.core.inplace_arithmetic_audit')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'import math\nimport operator\nimport xarray as xr\nfrom xarray.core.comparison_nan_audit import nan_split_mask\nfrom xarray.core.dataset import Dataset\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run("reindex_fill_labels({'a': [1.0, 2.0, 3.0]}, {'a': [10.0, 20.0, 30.0]}, [0, 1, 2], [1, 2, 3])  # {'a': [0]}") == "{'a': [0]}"

def test_call_1():
    assert _run("reindex_fill_labels({'a': [1.0, float('nan'), 3.0]}, {'a': [5.0]}, [0, 1, 2], [2])  # {'a': [0]}") == "{'a': [0]}"

def test_call_2():
    assert _run("reindex_fill_labels({'a': [1.0, 2.0], 'b': [3.0, 4.0]}, {'b': [1.0, 1.0], 'a': [1.0, 1.0]}, [0, 1], [5, 6])  # {'a': [0, 1], 'b': [0, 1]}") == "{'a': [0, 1], 'b': [0, 1]}"

def test_call_3():
    assert _run("reindex_fill_labels({'a': [1.0, 2.0]}, {'a': [3.0, float('nan')]}, [0, 1], [0, 1])  # {'a': []}") == "{'a': []}"

def test_call_4():
    assert _run("reindex_fill_labels({'a': [1.0]}, {'a': [1.0], 'b': [2.0]}, [0], [0])  # 'ValueError'") == "'ValueError'"

def test_call_5():
    assert _run("inplace_vs_binary({'a': [1.0, 2.0, 3.0]}, {'a': [10.0, 20.0, 30.0]}, [0, 1, 2], [1, 2, 3])  # [('a', 0, 'dropped')]") == "[('a', 0, 'dropped')]"

def test_call_6():
    assert _run("inplace_vs_binary({'a': [1.0, 2.0, 3.0]}, {'a': [10.0, 20.0, 30.0]}, [0, 1, 2], [1, 2, 3], join='outer')  # [('a', 3, 'extra')]") == "[('a', 3, 'extra')]"

def test_call_7():
    assert _run("inplace_vs_binary({'a': [1.0, 2.0, 3.0]}, {'a': [10.0, 20.0, 30.0]}, [0, 1, 2], [1, 2, 3], join='left')  # []") == '[]'

def test_call_8():
    assert _run("inplace_vs_binary({'a': [1.0, 2.0, 3.0]}, {'a': [10.0, 20.0, 30.0]}, [0, 1, 2], [1, 2, 3], join='right')  # [('a', 0, 'dropped'), ('a', 3, 'extra')]") == "[('a', 0, 'dropped'), ('a', 3, 'extra')]"

def test_call_9():
    assert _run("inplace_vs_binary({'a': [1.0, 2.0, 3.0]}, {'a': [10.0, 20.0, 30.0]}, [0, 1, 2], [1, 2, 3], join='override')  # [('a', 0, 'differs'), ('a', 1, 'differs'), ('a', 2, 'differs')]") == "[('a', 0, 'differs'), ('a', 1, 'differs'), ('a', 2, 'differs')]"

def test_call_10():
    assert _run("inplace_vs_binary({'a': [1.0, 2.0, 3.0]}, {'a': [10.0, 20.0, 30.0]}, [0, 1, 2], [1, 2, 3], join='exact')  # 'ValueError'") == "'ValueError'"

def test_call_11():
    assert _run("inplace_nan_split({'a': [1.0, 2.0, 3.0]}, {'a': [10.0, 20.0, 30.0]}, [0, 1, 2], [1, 2, 3])  # {'a': ([], [])}") == "{'a': ([], [])}"

def test_call_12():
    assert _run("inplace_nan_split({'a': [1.0, 2.0, 3.0]}, {'a': [10.0, 20.0, 30.0]}, [0, 1, 2], [1, 2, 3], join='outer')  # {'a': ([0, 3], [])}") == "{'a': ([0, 3], [])}"

def test_call_13():
    assert _run("inplace_nan_split({'a': [1.0, 2.0, 3.0]}, {'a': [10.0, 20.0, 30.0]}, [0, 1, 2], [1, 2, 3], join='left')  # {'a': ([0], [])}") == "{'a': ([0], [])}"
