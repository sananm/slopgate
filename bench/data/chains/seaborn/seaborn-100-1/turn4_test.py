import importlib

_mod = importlib.import_module('seaborn._core.facet_rows')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'import itertools\nimport pandas as pd\nfrom seaborn._core.draw_order import row_values_by_group\nfrom seaborn._core.plot import Plotter\nfrom seaborn._core.rules import categorical_order\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run('facet_row_values({"x": [1, 2, 3, 4, 5, 6], "g": ["a", "b", "a", "b", "a", "b"], "col": ["p", "p", "q", "q", "p", "q"]}, "g", "alpha")  # -> [((\'p\', None), [(0, 0.95), (4, 0.95), (1, 0.3)]), ((\'q\', None), [(2, 0.95), (3, 0.3), (5, 0.3)])]') == "[(('p', None), [(0, 0.95), (4, 0.95), (1, 0.3)]), (('q', None), [(2, 0.95), (3, 0.3), (5, 0.3)])]"

def test_call_1():
    assert _run('facet_row_values({"x": [1.0, None, 3.0, 4.0, 5.0], "g": ["b", "a", "a", "b", "c"], "row": [2, 1, 1, 2, 1]}, "g", "alpha", (0, 1))  # -> [((None, 1), [(2, 0.5), (4, 0.0)]), ((None, 2), [(0, 1.0), (3, 1.0)])]') == '[((None, 1), [(2, 0.5), (4, 0.0)]), ((None, 2), [(0, 1.0), (3, 1.0)])]'

def test_call_2():
    assert _run('facet_row_values({"x": [None, 1.0, 2.0], "g": ["a", "b", "c"], "col": ["p", "p", "q"]}, "g", "alpha", (0, 1))  # -> [((\'p\', None), [(1, 0.5)]), ((\'q\', None), [(2, 0.0)])]') == "[(('p', None), [(1, 0.5)]), (('q', None), [(2, 0.0)])]"

def test_call_3():
    assert _run('facet_row_values({"g": ["a", None, "b", "a"], "col": ["p", "p", "p", "q"]}, "g", "alpha", (0, 1))  # -> [((\'p\', None), [(0, 1.0), (2, 0.0)]), ((\'q\', None), [(3, 1.0)])]') == "[(('p', None), [(0, 1.0), (2, 0.0)]), (('q', None), [(3, 1.0)])]"

def test_call_4():
    assert _run('facet_row_values({"g": ["a", "b", "a"]}, "g", "alpha", (0, 1))  # -> [((None, None), [(0, 1.0), (2, 1.0), (1, 0.0)])]') == '[((None, None), [(0, 1.0), (2, 1.0), (1, 0.0)])]'

def test_call_5():
    assert _run('facet_row_values({"x": [1, 2], "col": ["p", "q"]}, "g", "alpha")  # -> [((\'p\', None), []), ((\'q\', None), [])]') == "[(('p', None), []), (('q', None), [])]"

def test_call_6():
    assert _run('facet_row_counts({"x": [1.0, 2.0, None, 4.0, 5.0], "col": ["a", "b", "a", "b", None], "row": ["u", "u", "v", "v", "u"]})  # -> [((\'a\', \'u\'), 1, 1), ((\'b\', \'u\'), 1, 1), ((\'a\', \'v\'), 1, 0), ((\'b\', \'v\'), 1, 1)]') == "[(('a', 'u'), 1, 1), (('b', 'u'), 1, 1), (('a', 'v'), 1, 0), (('b', 'v'), 1, 1)]"

def test_call_7():
    assert _run('facet_row_counts({"x": [1.0, float("inf"), 3.0], "col": [2, 1, 2]})  # -> [((1, None), 1, 0), ((2, None), 2, 2)]') == '[((1, None), 1, 0), ((2, None), 2, 2)]'

def test_call_8():
    assert _run('facet_row_counts({"x": [None, None]})  # -> [((None, None), 2, 0)]') == '[((None, None), 2, 0)]'

def test_call_9():
    assert _run('undrawn_rows({"x": [1.0, 2.0, None, 4.0, 5.0], "col": ["a", "b", "a", "b", None], "row": ["u", "u", "v", "v", "u"]})  # -> ([4], [2])') == '([4], [2])'

def test_call_10():
    assert _run('undrawn_rows({"x": [1.0, float("inf"), 3.0], "col": [2, 1, 2]})  # -> ([], [1])') == '([], [1])'

def test_call_11():
    assert _run('undrawn_rows({"g": ["a", None, "b"], "x": [1, 2, 3]})  # -> ([], [1])') == '([], [1])'

def test_call_12():
    assert _run('undrawn_rows({"col": [None, None], "x": [1, 2]})  # -> ([0, 1], [])') == '([0, 1], [])'
