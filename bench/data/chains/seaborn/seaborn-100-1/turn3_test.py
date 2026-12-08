import importlib

_mod = importlib.import_module('seaborn._core.draw_order')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'import numpy as np\nimport pandas as pd\nfrom seaborn._core.group_levels import group_value_grid\nfrom seaborn._core.plot import Plotter\nfrom seaborn._core.properties import PROPERTIES\nfrom seaborn._core.rules import categorical_order\nfrom seaborn._core.scales import Nominal\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run("drawn_groups({'g': ['b', 'a', 'b', 'a'], 'y': [1, 2, 3, 4]}, {'g': 'alpha'})  # [(('b',), 2, (0.95,)), (('a',), 2, (0.3,))]") == "[(('b',), 2, (0.95,)), (('a',), 2, (0.3,))]"

def test_call_1():
    assert _run("drawn_groups({'g': ['a', 'b', 'c'], 'y': [1.0, None, 3.0]}, {'g': 'alpha'})  # [(('a',), 1, (0.95,)), (('c',), 1, (0.3,))]") == "[(('a',), 1, (0.95,)), (('c',), 1, (0.3,))]"

def test_call_2():
    assert _run("drawn_groups({'g': ['x', 'y', 'x'], 'h': ['p', 'p', 'q'], 'v': [1, 2, 3]}, {'g': 'alpha', 'h': 'pointsize'})  # [(('x', 'p'), 1, (0.95, 8.0)), (('x', 'q'), 1, (0.95, 2.0)), (('y', 'p'), 1, (0.3, 8.0))]") == "[(('x', 'p'), 1, (0.95, 8.0)), (('x', 'q'), 1, (0.95, 2.0)), (('y', 'p'), 1, (0.3, 8.0))]"

def test_call_3():
    assert _run("drawn_groups({'g': ['a', 'b', 'a'], 'y': [float('inf'), 1.0, 2.0]}, {'g': 'pointsize'})  # [(('a',), 1, (8.0,)), (('b',), 1, (2.0,))]") == "[(('a',), 1, (8.0,)), (('b',), 1, (2.0,))]"

def test_call_4():
    assert _run("drawn_groups({'g': [3, 1, 2, 1]}, {'g': 'alpha'})  # [((1,), 2, (0.3,)), ((2,), 1, (0.625,)), ((3,), 1, (0.95,))]") == '[((1,), 2, (0.3,)), ((2,), 1, (0.625,)), ((3,), 1, (0.95,))]'

def test_call_5():
    assert _run("drawn_groups({'y': [1, 2, 3]}, {'g': 'alpha'})  # [((), 3, ())]") == '[((), 3, ())]'

def test_call_6():
    assert _run("drawn_groups({'g': ['a', None], 'y': [None, 1.0]}, {'g': 'alpha'})  # []") == '[]'

def test_call_7():
    assert _run("skipped_groups({'g': ['x', 'y', 'x'], 'h': ['p', 'p', 'q'], 'v': [1, 2, 3]}, {'g': 'alpha', 'h': 'pointsize'})  # [('y', 'q')]") == "[('y', 'q')]"

def test_call_8():
    assert _run("skipped_groups({'g': ['a', 'b', 'c'], 'y': [1.0, None, 3.0]}, {'g': 'alpha'})  # [('b',)]") == "[('b',)]"

def test_call_9():
    assert _run("row_values_by_group({'g': ['b', 'a', 'b'], 'y': [1, 2, 3]}, 'g', 'alpha')  # [(0, 0.95), (2, 0.95), (1, 0.3)]") == '[(0, 0.95), (2, 0.95), (1, 0.3)]'

def test_call_10():
    assert _run("row_values_by_group({'g': ['a', 'b', 'c', 'a'], 'y': [1.0, 2.0, None, 4.0]}, 'g', 'pointsize', [3, 6, 9])  # [(0, 3.0), (3, 3.0), (1, 6.0)]") == '[(0, 3.0), (3, 3.0), (1, 6.0)]'

def test_call_11():
    assert _run("row_values_by_group({'g': ['u', 'v', 'w']}, 'g', 'pointsize', (1, 7))  # [(0, 7.0), (1, 5.0), (2, 1.0)]") == '[(0, 7.0), (1, 5.0), (2, 1.0)]'

def test_call_12():
    assert _run("row_values_by_group({'g': ['a', 'b', 'a']}, 'g', 'alpha', {'a': 0.2, 'b': 0.8})  # [(0, 0.2), (2, 0.2), (1, 0.8)]") == '[(0, 0.2), (2, 0.2), (1, 0.8)]'

def test_call_13():
    assert _run("row_values_by_group({'y': [1]}, 'g', 'alpha')  # []") == '[]'
