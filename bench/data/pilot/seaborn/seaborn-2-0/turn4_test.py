import importlib

_mod = importlib.import_module('seaborn.category_outliers')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'from seaborn._base import infer_orient\nfrom seaborn.category_axes import categorical_axis_levels, category_positions\nfrom seaborn.category_contrasts import value_extents\nfrom seaborn.category_spreads import rescale_within_levels\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run("flag_extremes(['a', 'a', 'a', 'b', 'b'], [1, 2, 3, 5, 5])  # ['low', 'inner', 'high', 'flat', 'flat']") == "['low', 'inner', 'high', 'flat', 'flat']"

def test_call_1():
    assert _run("flag_extremes(['a', 'a', 'a'], [0, 9999, 10000])  # ['low', 'high', 'high']") == "['low', 'high', 'high']"

def test_call_2():
    assert _run("flag_extremes([1, 1, None, 2, 2], [4.0, 6.0, 9.0, 3.0, 7.0])  # ['low', 'high', None, 'low', 'high']") == "['low', 'high', None, 'low', 'high']"

def test_call_3():
    assert _run("flag_extremes(['a', 'a', 'a', 'b'], [1.0, None, 4.0, 2.0])  # ['low', None, 'high', 'flat']") == "['low', None, 'high', 'flat']"

def test_call_4():
    assert _run("flag_extremes(y=[3, 1, 2])  # ['high', 'low', 'inner']") == "['high', 'low', 'inner']"

def test_call_5():
    assert _run("count_extremes([1, 1, None, 2, 2], [4.0, 6.0, 9.0, 3.0, 7.0])  # [('1.0', 1, 1), ('2.0', 1, 1)]") == "[('1.0', 1, 1), ('2.0', 1, 1)]"

def test_call_6():
    assert _run("count_extremes(['a', 'b', 'a', 'b', 'a'], [1, 5, 3, 5, 2], order=['b', 'a', 'c'])  # [('b', 0, 0), ('a', 1, 1), ('c', 0, 0)]") == "[('b', 0, 0), ('a', 1, 1), ('c', 0, 0)]"

def test_call_7():
    assert _run("count_extremes([2.0, 8.0, 5.0, 1.0], ['p', 'q', 'p', 'q'])  # [('p', 1, 1), ('q', 1, 1)]") == "[('p', 1, 1), ('q', 1, 1)]"

def test_call_8():
    assert _run("count_extremes(['a', 'a', 'a', 'a'], [0, 1, 9999, 10000])  # [('a', 2, 2)]") == "[('a', 2, 2)]"

def test_call_9():
    assert _run("count_extremes([True, False, True, False], [1.5, 2.5, 3.5, 4.5])  # [('False', 1, 1), ('True', 1, 1)]") == "[('False', 1, 1), ('True', 1, 1)]"

def test_call_10():
    assert _run("count_extremes(y=[3, 1, 2])  # [('', 1, 1)]") == "[('', 1, 1)]"

def test_call_11():
    assert _run("extreme_rows(['a', 'b', 'a', 'b', 'a'], [1, 5, 3, 5, 2], order=['b', 'a', 'c'])  # [('a', 0), ('a', 2)]") == "[('a', 0), ('a', 2)]"

def test_call_12():
    assert _run("extreme_rows(['a', 'b', 'a', 'b', 'a'], [1, 5, 3, 5, 2], order=['b', 'a', 'c'], side='high')  # [('a', 2)]") == "[('a', 2)]"

def test_call_13():
    assert _run("extreme_rows(['b', 'a', 'b', 'a'], [1, 2, 3, 4])  # [('b', 0), ('b', 2), ('a', 1), ('a', 3)]") == "[('b', 0), ('b', 2), ('a', 1), ('a', 3)]"
