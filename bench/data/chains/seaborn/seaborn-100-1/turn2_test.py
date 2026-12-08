import importlib

_mod = importlib.import_module('seaborn._core.group_levels')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'import numpy as np\nimport pandas as pd\nfrom seaborn._core.groupby import GroupBy\nfrom seaborn._core.interval_levels import level_values\nfrom seaborn._core.properties import PROPERTIES\nfrom seaborn._core.scales import Nominal\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run("group_value_grid({'a': ['x', 'y', 'x'], 'b': ['p', 'p', 'q']}, {'a': 'alpha', 'b': 'stroke'})  # [(('x', 'p'), (0.95, 2.5)), (('x', 'q'), (0.95, 0.25)), (('y', 'p'), (0.3, 2.5)), (('y', 'q'), (0.3, 0.25))]") == "[(('x', 'p'), (0.95, 2.5)), (('x', 'q'), (0.95, 0.25)), (('y', 'p'), (0.3, 2.5)), (('y', 'q'), (0.3, 0.25))]"

def test_call_1():
    assert _run("group_value_grid({'g': ['b', 'a', 'b']}, {'g': 'pointsize'})  # [(('b',), (8.0,)), (('a',), (2.0,))]") == "[(('b',), (8.0,)), (('a',), (2.0,))]"

def test_call_2():
    assert _run("group_value_grid({'n': [3, 1, 2, 1]}, {'n': 'alpha'})  # [((1,), (0.3,)), ((2,), (0.625,)), ((3,), (0.95,))]") == '[((1,), (0.3,)), ((2,), (0.625,)), ((3,), (0.95,))]'

def test_call_3():
    assert _run("group_value_grid({'f': [True, False, True]}, {'f': 'alpha'})  # [((False,), (0.3,)), ((True,), (0.95,))]") == '[((False,), (0.3,)), ((True,), (0.95,))]'

def test_call_4():
    assert _run("group_value_grid({'a': ['x', None, 'y']}, {'a': 'alpha', 'zz': 'stroke'})  # [(('x',), (0.95,)), (('y',), (0.3,))]") == "[(('x',), (0.95,)), (('y',), (0.3,))]"

def test_call_5():
    assert _run("group_value_grid({'a': [1]}, {'q': 'alpha'})  # []") == '[]'

def test_call_6():
    assert _run("code_values(['b', 'a', 'c'], 'alpha', [0, 2, None, 1])  # [0.95, 0.3, None, 0.625]") == '[0.95, 0.3, None, 0.625]'

def test_call_7():
    assert _run("code_values([10, 2, 5], 'pointsize', [0, 1, 2])  # [8.0, 5.831, 2.0]") == '[8.0, 5.831, 2.0]'

def test_call_8():
    assert _run("code_values(['x', 'y'], 'stroke', [1, 1, 0], {'x': 1.0, 'y': 3.0})  # [3.0, 3.0, 1.0]") == '[3.0, 3.0, 1.0]'

def test_call_9():
    assert _run("code_values(['u', 'v', 'w'], 'alpha', [2, 0], (0.2, 0.6))  # [0.2, 0.6]") == '[0.2, 0.6]'

def test_call_10():
    assert _run("code_values(['a'], 'alpha', [])  # []") == '[]'

def test_call_11():
    assert _run("level_spacing(3, 'pointsize')  # [2.169, 3.831]") == '[2.169, 3.831]'

def test_call_12():
    assert _run("level_spacing(5, 'offset')  # [1.25, 1.25, 1.25, 1.25]") == '[1.25, 1.25, 1.25, 1.25]'

def test_call_13():
    assert _run("level_spacing(1, 'stroke')  # []") == '[]'
