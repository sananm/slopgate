import importlib

_mod = importlib.import_module('xarray.core.attr_propagation')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'import operator\nimport xarray as xr\nfrom xarray.core.arithmetic_attrs import conflicting_attrs\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run('chained_attrs([]) == {}') == 'True'

def test_call_1():
    assert _run("chained_attrs([{'k': 'v'}]) == {'k': 'v'}") == 'True'

def test_call_2():
    assert _run("chained_attrs([{'units': 'm', 'src': 'a'}, {'units': 's', 'src': 'a'}, {'units': 's'}]) == {'src': 'a', 'units': 's'}") == 'True'

def test_call_3():
    assert _run("list(chained_attrs([{'x': 1, 'y': 2}, {'y': 2, 'x': 5, 'z': 0}]).items()) == [('y', 2), ('z', 0)]") == 'True'

def test_call_4():
    assert _run("chained_attrs([{'a': 1, 'b': 2}, {'a': 1.0, 'b': 3}, {'b': 2}]) == {'a': 1, 'b': 2}") == 'True'

def test_call_5():
    assert _run('repr(chained_attrs([{\'fill\': float(\'nan\')}, {\'fill\': float(\'nan\')}])) == "{\'fill\': nan}"') == 'True'

def test_call_6():
    assert _run("resurfaced_attrs([{'u': 'm'}, {'u': 's'}, {'u': 'm'}]) == [('u', 1, 'm')]") == 'True'

def test_call_7():
    assert _run("resurfaced_attrs([{'a': 1, 'b': 2}, {'a': 1.0, 'b': 3}, {'b': 2}]) == [('b', 1, 2)]") == 'True'

def test_call_8():
    assert _run("resurfaced_attrs([{'p': 1, 'q': 1}, {'p': 2, 'q': 2}, {'q': 3}]) == [('q', 1, 3)]") == 'True'

def test_call_9():
    assert _run("equality_mask({'a': [1.0, 2.0, 3.0], 'b': [0.0, 0.0, 0.0]}, {'a': [2.0, 3.0, 9.0], 'c': [1.0, 1.0, 1.0]}, [0, 1, 2], [1, 2, 3], 'inner') == {'a': [True, True]}") == 'True'

def test_call_10():
    assert _run("equality_mask({'a': [1.0, 2.0, 3.0], 'b': [0.0, 0.0, 0.0]}, {'a': [2.0, 3.0, 9.0], 'c': [1.0, 1.0, 1.0]}, [0, 1, 2], [1, 2, 3], 'outer') == {'a': [False, True, True, False], 'b': [False, False, False, False], 'c': [False, False, False, False]}") == 'True'

def test_call_11():
    assert _run("equality_mask({'a': [1.0, 2.0, 3.0], 'b': [0.0, 0.0, 0.0]}, {'a': [2.0, 3.0, 9.0], 'c': [1.0, 1.0, 1.0]}, [0, 1, 2], [1, 2, 3], 'right') == {'a': [True, True, False], 'c': [False, False, False]}") == 'True'

def test_call_12():
    assert _run("equality_mask({'a': [1.0, 2.0, 3.0]}, {'a': [2.0, 3.0, 9.0]}, [0, 1, 2], [1, 2, 3], 'exact') == 'ValueError'") == 'True'

def test_call_13():
    assert _run("equality_mask({'a': [1.0, 2.0]}, {'a': [1.0, 5.0]}, [0, 1], [0, 1], 'exact') == {'a': [True, False]}") == 'True'
