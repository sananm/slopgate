import importlib

_mod = importlib.import_module('seaborn.category_tails')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'from seaborn._base import infer_orient\nfrom seaborn.category_axes import categorical_axis_levels, category_positions\nfrom seaborn.category_outliers import count_extremes, extreme_rows, flag_extremes\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run("extreme_shares(x=['a', 'a', 'a', 'b', 'b'], y=[1, 2, 3, 5, 5])  # [('a', 0.667), ('b', 0.0)]") == "[('a', 0.667), ('b', 0.0)]"

def test_call_1():
    assert _run("extreme_shares(x=[1.0, 1.0, 2.0, 2.0, 2.0], y=[0.5, 3.0, 4.0, 6.0, 9.0])  # [('1.0', 1.0), ('2.0', 0.667)]") == "[('1.0', 1.0), ('2.0', 0.667)]"

def test_call_2():
    assert _run("extreme_shares(x=['a', 'b', 'a', 'c'], y=[1, 2, 3, 4], order=['c', 'a', 'z'])  # [('c', 0.0), ('a', 1.0), ('z', None)]") == "[('c', 0.0), ('a', 1.0), ('z', None)]"

def test_call_3():
    assert _run("extreme_shares(y=[3, 1, 2, 3])  # [('', 0.75)]") == "[('', 0.75)]"

def test_call_4():
    assert _run("extreme_shares(x=['a', 'a', 'a', 'a'], y=[0.0, 0.3, 500.0, 1000.0], side='low')  # [('a', 0.5)]") == "[('a', 0.5)]"

def test_call_5():
    assert _run("extreme_shares(x=[True, False, True, False, True], y=[1.0, 2.0, 3.0, 2.0, 5.0])  # [('False', 0.0), ('True', 0.667)]") == "[('False', 0.0), ('True', 0.667)]"

def test_call_6():
    assert _run("extreme_shares(x=[1, 5, 3, 2], y=['u', 'u', 'v', 'v'], side='high')  # [('u', 0.5), ('v', 0.5)]") == "[('u', 0.5), ('v', 0.5)]"

def test_call_7():
    assert _run("crowded_tails(x=['p', 'p', 'p', 'q', 'q', 'q'], y=[1, 1, 5, 2, 7, 7])  # [('p', 'low', 2), ('q', 'high', 2)]") == "[('p', 'low', 2), ('q', 'high', 2)]"

def test_call_8():
    assert _run("crowded_tails(x=['p', 'p', 'p', 'q', 'q', 'q'], y=[1, 1, 5, 2, 7, 7], min_count=1)  # [('p', 'low', 2), ('p', 'high', 1), ('q', 'low', 1), ('q', 'high', 2)]") == "[('p', 'low', 2), ('p', 'high', 1), ('q', 'low', 1), ('q', 'high', 2)]"

def test_call_9():
    assert _run("crowded_tails(x=[2, 2, 2, 1, 1], y=[10.0, 10.004, 20.0, 3.0, 3.0])  # [('2', 'low', 2)]") == "[('2', 'low', 2)]"

def test_call_10():
    assert _run("extreme_label_map(x=['b', 'a', 'b', 'a', 'b'], y=[1, 4, 3, 2, 2])  # {'b': [0, 2], 'a': [1, 3]}") == "{'b': [0, 2], 'a': [1, 3]}"

def test_call_11():
    assert _run("extreme_label_map(x=[1, 2, 1, 2], y=[5.0, 1.0, 7.0, 1.0], order=[2, 1, 3])  # {'2': [], '1': [0, 2], '3': []}") == "{'2': [], '1': [0, 2], '3': []}"

def test_call_12():
    assert _run("extreme_label_map(x=[4.0, 9.0, 4.0])  # {'': [0, 1, 2]}") == "{'': [0, 1, 2]}"
