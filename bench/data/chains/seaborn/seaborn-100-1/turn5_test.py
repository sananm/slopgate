import importlib

_mod = importlib.import_module('seaborn._core.facet_audit')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'import itertools\nimport numpy as np\nimport pandas as pd\nfrom seaborn._core.facet_rows import undrawn_rows\nfrom seaborn._core.plot import Plotter\nfrom seaborn._core.rules import categorical_order\nfrom seaborn.utils import _version_predates\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run("subplot_dropped_rows({'x': [1, 2, None, 4], 'col': ['a', 'b', 'a', None]})  # [(('a', None), [2]), (('b', None), [])]") == "[(('a', None), [2]), (('b', None), [])]"

def test_call_1():
    assert _run("subplot_dropped_rows({'x': [1.0, float('inf'), 3.0, 4.0], 'y': [1, 2, None, 4], 'row': [2, 1, 1, 2]})  # [((None, 1), [1, 2]), ((None, 2), [])]") == '[((None, 1), [1, 2]), ((None, 2), [])]'

def test_call_2():
    assert _run("subplot_dropped_rows({'x': [1, None, 3, 4], 'col': ['a', 'b', 'a', 'b'], 'row': ['u', 'u', 'v', None]})  # [(('a', 'u'), []), (('b', 'u'), [1]), (('a', 'v'), []), (('b', 'v'), [])]") == "[(('a', 'u'), []), (('b', 'u'), [1]), (('a', 'v'), []), (('b', 'v'), [])]"

def test_call_3():
    assert _run("subplot_dropped_rows({'x': [1, 2]})  # [((None, None), [])]") == '[((None, None), [])]'

def test_call_4():
    assert _run("level_row_counts({'g': ['p', 'q', 'p', 'r', 'q'], 'x': [1, 2, None, 4, 5], 'col': ['a', 'a', 'b', 'b', 'b']}, 'g')  # [(('a', None), [('p', 1), ('q', 1), ('r', 0)]), (('b', None), [('p', 0), ('q', 1), ('r', 1)])]") == "[(('a', None), [('p', 1), ('q', 1), ('r', 0)]), (('b', None), [('p', 0), ('q', 1), ('r', 1)])]"

def test_call_5():
    assert _run("level_row_counts({'g': [3, 1, 3, 2], 'x': [1, 1, 1, 1]}, 'g')  # [((None, None), [(1, 1), (2, 1), (3, 2)])]") == '[((None, None), [(1, 1), (2, 1), (3, 2)])]'

def test_call_6():
    assert _run("level_row_counts({'g': ['a', 'b', 'a'], 'x': [1.0, float('inf'), 2.0]}, 'g')  # [((None, None), [('a', 2), ('b', 0)])]") == "[((None, None), [('a', 2), ('b', 0)])]"

def test_call_7():
    assert _run("level_row_counts({'g': ['a', None, 'a'], 'x': [1, 2, 3]}, 'g')  # [((None, None), [('a', 2)])]") == "[((None, None), [('a', 2)])]"

def test_call_8():
    assert _run("level_row_counts({'x': [1, 2, None, 4], 'col': ['a', 'b', 'a', None]}, 'z')  # [(('a', None), []), (('b', None), [])]") == "[(('a', None), []), (('b', None), [])]"

def test_call_9():
    assert _run("undrawn_reasons({'x': [1, 2, None, 4], 'col': ['a', 'b', 'a', None]})  # [(2, 'x'), (3, 'col')]") == "[(2, 'x'), (3, 'col')]"

def test_call_10():
    assert _run("undrawn_reasons({'x': [1.0, float('inf'), 3.0, 4.0], 'y': [1, 2, None, 4], 'row': [2, 1, 1, 2]})  # [(1, 'x'), (2, 'y')]") == "[(1, 'x'), (2, 'y')]"

def test_call_11():
    assert _run("undrawn_reasons({'x': [1, 2], 'col': [None, 'a'], 'row': [None, 'u']})  # [(0, 'col')]") == "[(0, 'col')]"

def test_call_12():
    assert _run("undrawn_reasons({'x': [None, 1], 'y': [None, 2]})  # [(0, 'x')]") == "[(0, 'x')]"

def test_call_13():
    assert _run("undrawn_reasons({'x': [1, 2]})  # []") == '[]'
