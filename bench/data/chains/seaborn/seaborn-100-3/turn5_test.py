import importlib

_mod = importlib.import_module('seaborn.categorical_axis_diagnostics')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'import pandas as pd\nfrom seaborn._base import VectorPlotter\nfrom seaborn.hue_color_diagnostics import column_roles\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run("categorical_axis_levels([10, 2, 33])  # -> ['2', '10', '33']") == "['2', '10', '33']"

def test_call_1():
    assert _run("categorical_axis_levels(['10', '2', '33'])  # -> ['10', '2', '33']") == "['10', '2', '33']"

def test_call_2():
    assert _run("categorical_axis_levels([3, 1, None, 2])  # -> ['1.0', '2.0', '3.0']") == "['1.0', '2.0', '3.0']"

def test_call_3():
    assert _run("categorical_axis_levels([True, False, True])  # -> ['False', 'True']") == "['False', 'True']"

def test_call_4():
    assert _run("categorical_axis_levels([1, 2, 3], order=[3, 5])  # -> ['3', '5']") == "['3', '5']"

def test_call_5():
    assert _run("categorical_axis_levels([1.5, 0.5, 2.0], formatter='{:g}'.format)  # -> ['0.5', '1.5', '2']") == "['0.5', '1.5', '2']"

def test_call_6():
    assert _run("excluded_column_axes({'a': [1, 2, 3], 'b': ['y', 'x', 'y'], 'c': [True, False, True], 'd': [None, None, None]})  # -> [('a', 'numeric', None), ('b', 'categorical', ('y', 'x')), ('c', 'numeric', None), ('d', 'numeric', None)]") == "[('a', 'numeric', None), ('b', 'categorical', ('y', 'x')), ('c', 'numeric', None), ('d', 'numeric', None)]"

def test_call_7():
    assert _run("excluded_column_axes({'m': ['a', 1, 'a'], 'z': [0, 1, 1]})  # -> [('m', 'categorical', ('a', '1')), ('z', 'numeric', None)]") == "[('m', 'categorical', ('a', '1')), ('z', 'numeric', None)]"

def test_call_8():
    assert _run("categorical_axis_state({'v': [3, 1, None, 3]}, 'v')  # -> ('numeric', False, [('1.0', 1), ('3.0', 2)])") == "('numeric', False, [('1.0', 1), ('3.0', 2)])"

def test_call_9():
    assert _run("categorical_axis_state({'v': [3, 1, 3]}, 'v', order=[3, 5])  # -> ('numeric', True, [('3', 2), ('5', 0)])") == "('numeric', True, [('3', 2), ('5', 0)])"

def test_call_10():
    assert _run("categorical_axis_state({'g': ['b', 'a', 'b', None]}, 'g')  # -> ('categorical', False, [('b', 2), ('a', 1)])") == "('categorical', False, [('b', 2), ('a', 1)])"

def test_call_11():
    assert _run("categorical_axis_state({'v': [3.0, 1.0, 3.0]}, 'v', order=[3])  # -> ('numeric', True, [('3', 0)])") == "('numeric', True, [('3', 0)])"
