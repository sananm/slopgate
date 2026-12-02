import importlib

_mod = importlib.import_module('seaborn.category_contrasts')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'import numpy as np\nimport pandas as pd\nfrom numbers import Number\nfrom seaborn._base import infer_orient\nfrom seaborn.category_axes import categorical_axis_levels, category_positions, category_summary\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run("tally_levels(x=['b', 'a', 'b', 'c'])  # [('b', 2), ('a', 1), ('c', 1)]") == "[('b', 2), ('a', 1), ('c', 1)]"

def test_call_1():
    assert _run("tally_levels(y=[3, 1, None, 3], stat='percent')  # [('1.0', 33.333), ('3.0', 66.667)]") == "[('1.0', 33.333), ('3.0', 66.667)]"

def test_call_2():
    assert _run("tally_levels(x=[True, False, True], stat='proportion')  # [('False', 0.333), ('True', 0.667)]") == "[('False', 0.333), ('True', 0.667)]"

def test_call_3():
    assert _run("tally_levels(x=['lo', 'hi', 'lo', 'mid'], order=['lo', 'mid', 'hi', 'none'])  # [('lo', 2), ('mid', 1), ('hi', 1), ('none', 0)]") == "[('lo', 2), ('mid', 1), ('hi', 1), ('none', 0)]"

def test_call_4():
    assert _run("tally_levels(y=[2, 10, 2, 1])  # [('1', 1), ('2', 2), ('10', 1)]") == "[('1', 1), ('2', 2), ('10', 1)]"

def test_call_5():
    assert _run("tally_levels(x=['a', None, 'a', 'b'], stat='probability')  # [('a', 0.667), ('b', 0.333)]") == "[('a', 0.667), ('b', 0.333)]"

def test_call_6():
    assert _run("mean_contrasts(x=['a', 'b', 'a', 'c'], y=[1.0, 4.0, 3.0, 10.0])  # [('b', 2.0), ('c', 8.0)]") == "[('b', 2.0), ('c', 8.0)]"

def test_call_7():
    assert _run("mean_contrasts(x=[1, 2, 1, 2], y=[0.5, 1.5, 2.5, 3.5], orient='x', reference=2)  # [('1', -1.0)]") == "[('1', -1.0)]"

def test_call_8():
    assert _run("mean_contrasts(x=[1, None, 2, 1], y=[2.0, 5.0, 6.0, 4.0], orient='x', reference=2)  # [('1.0', -3.0)]") == "[('1.0', -3.0)]"

def test_call_9():
    assert _run("mean_contrasts(y=['p', 'q', 'p', 'r'], x=[2, 9, 4, 1], reference='q')  # [('p', -6.0), ('r', -8.0)]") == "[('p', -6.0), ('r', -8.0)]"

def test_call_10():
    assert _run("mean_contrasts(x=['a', 'b', 'a'], y=[1.0, 2.0, 5.0], order=['b', 'a', 'z'])  # [('a', 1.0), ('z', None)]") == "[('a', 1.0), ('z', None)]"

def test_call_11():
    assert _run("value_extents(x=['a', 'b', 'a', 'b', 'c'], y=[3, 7, 1, None, 2])  # [('a', 1.0, 3.0), ('b', 7.0, 7.0), ('c', 2.0, 2.0)]") == "[('a', 1.0, 3.0), ('b', 7.0, 7.0), ('c', 2.0, 2.0)]"

def test_call_12():
    assert _run("value_extents(x=[4.0, 9.5, 2.0])  # [('', 2.0, 9.5)]") == "[('', 2.0, 9.5)]"

def test_call_13():
    assert _run("value_extents(y=['p', 'q', 'p'], x=[5, 1, 8], order=['q', 'p', 'r'])  # [('q', 1.0, 1.0), ('p', 5.0, 8.0), ('r', None, None)]") == "[('q', 1.0, 1.0), ('p', 5.0, 8.0), ('r', None, None)]"
