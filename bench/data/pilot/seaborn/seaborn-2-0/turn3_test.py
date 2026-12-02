import importlib

_mod = importlib.import_module('seaborn.category_spreads')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'import numpy as np\nimport pandas as pd\nfrom seaborn._base import infer_orient\nfrom seaborn.category_axes import category_positions\nfrom seaborn.category_contrasts import value_extents\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run("extent_widths(x=['a', 'b', 'a', 'b'], y=[1, 5, 4, 2.5])  # [('a', 3.0), ('b', 2.5)]") == "[('a', 3.0), ('b', 2.5)]"

def test_call_1():
    assert _run("extent_widths(x=[2, 1, None, 2], y=[0.5, 3.0, 9.0, 1.75])  # [('1.0', 0.0), ('2.0', 1.25)]") == "[('1.0', 0.0), ('2.0', 1.25)]"

def test_call_2():
    assert _run("extent_widths(x=['a', 'b', 'a'], y=[1, 2, 3], order=['b', 'z', 'a'])  # [('b', 0.0), ('z', None), ('a', 2.0)]") == "[('b', 0.0), ('z', None), ('a', 2.0)]"

def test_call_3():
    assert _run("extent_widths(y=[4, 1, 7])  # [('', 6.0)]") == "[('', 6.0)]"

def test_call_4():
    assert _run("extent_widths(x=[1, 2, 6], y=[0, 0, 1], orient='h')  # [('0', 1.0), ('1', 0.0)]") == "[('0', 1.0), ('1', 0.0)]"

def test_call_5():
    assert _run("overlapping_pairs(x=['a', 'b', 'c', 'a'], y=[1, 2, 10, 3])  # [('a', 'b')]") == "[('a', 'b')]"

def test_call_6():
    assert _run("overlapping_pairs(x=[1.0, 4.0, 4.0, 6.0], y=['p', 'q', 'r', 'q'])  # [('q', 'r')]") == "[('q', 'r')]"

def test_call_7():
    assert _run("overlapping_pairs(x=[True, False, True, False], y=[1.5, 2.0, 2.0, 0.5])  # [('False', 'True')]") == "[('False', 'True')]"

def test_call_8():
    assert _run("overlapping_pairs(x=['a', 'b'], y=[1, 1], order=['a', 'ghost', 'b'])  # [('a', 'b')]") == "[('a', 'b')]"

def test_call_9():
    assert _run("rescale_within_levels(x=['a', 'a', 'b', 'a', 'b'], y=[0, 10, 3, 5, 3])  # [0.0, 1.0, 0.0, 0.5, 0.0]") == '[0.0, 1.0, 0.0, 0.5, 0.0]'

def test_call_10():
    assert _run("rescale_within_levels(x=['a', None, 'a', 'a'], y=[2.0, 5.0, None, 8.0])  # [0.0, None, None, 1.0]") == '[0.0, None, None, 1.0]'

def test_call_11():
    assert _run("rescale_within_levels(x=['a', 'b', 'a', 'c'], y=[1, 2, 4, 3], order=['a', 'c'])  # [0.0, None, 1.0, 0.0]") == '[0.0, None, 1.0, 0.0]'

def test_call_12():
    assert _run('rescale_within_levels(x=[3, 1, 2])  # [1.0, 0.0, 0.5]') == '[1.0, 0.0, 0.5]'

def test_call_13():
    assert _run("rescale_within_levels(x=['g', 'g', 'g'], y=[0, 1, 3])  # [0.0, 0.333, 1.0]") == '[0.0, 0.333, 1.0]'
