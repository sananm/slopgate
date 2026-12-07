import importlib

_mod = importlib.import_module('seaborn.bivariate_bins')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'import numpy as np\nimport pandas as pd\nfrom seaborn._base import categorical_order\nfrom seaborn._statistics import Histogram\nfrom seaborn.bivariate_norms import discrete_axes, layer_color_limits\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run('joint_bin_edges([1, 2, 3, 4], [10, 20, 30, 40], bins=3)  # ([1.0, 2.0, 3.0, 4.0], [10.0, 20.0, 30.0, 40.0])') == '([1.0, 2.0, 3.0, 4.0], [10.0, 20.0, 30.0, 40.0])'

def test_call_1():
    assert _run("joint_bin_edges(['a', 'b', 'a', 'c'], [0, 1, 2, 3], bins=3)  # ([-0.5, 0.5, 1.5, 2.5], [0.0, 1.0, 2.0, 3.0])") == '([-0.5, 0.5, 1.5, 2.5], [0.0, 1.0, 2.0, 3.0])'

def test_call_2():
    assert _run('joint_bin_edges([0, 1, 2], [0, 5, 10], binwidth=(1, 5))  # ([0.0, 1.0, 2.0], [0.0, 5.0, 10.0])') == '([0.0, 1.0, 2.0], [0.0, 5.0, 10.0])'

def test_call_3():
    assert _run('joint_bin_edges([1, 2, 3], [1, 2, 3], discrete=True)  # ([0.5, 1.5, 2.5, 3.5], [0.5, 1.5, 2.5, 3.5])') == '([0.5, 1.5, 2.5, 3.5], [0.5, 1.5, 2.5, 3.5])'

def test_call_4():
    assert _run('joint_bin_edges([1, 2], [1, 2], bins=2, binrange=((0, 4), (0, 2)))  # ([0.0, 2.0, 4.0], [0.0, 1.0, 2.0])') == '([0.0, 2.0, 4.0], [0.0, 1.0, 2.0])'

def test_call_5():
    assert _run('joint_bin_edges([1, None, 3], [1, 9, 3], bins=2)  # ([1.0, 2.0, 3.0], [1.0, 2.0, 3.0])') == '([1.0, 2.0, 3.0], [1.0, 2.0, 3.0])'

def test_call_6():
    assert _run("hue_layer_limits([0, 0, 1, 1, 1], [0, 0, 0, 1, 1], ['a', 'a', 'b', 'b', 'b'], bins=2)  # [('a', 0.0, 2.0, 1), ('b', 0.0, 2.0, 2)]") == "[('a', 0.0, 2.0, 1), ('b', 0.0, 2.0, 2)]"

def test_call_7():
    assert _run("hue_layer_limits([0, 0, 1, 1, 1], [0, 0, 0, 1, 1], ['a', 'a', 'b', 'b', 'b'], bins=2, stat='probability')  # [('a', 0.0, 1.0, 1), ('b', 0.0, 1.0, 2)]") == "[('a', 0.0, 1.0, 1), ('b', 0.0, 1.0, 2)]"

def test_call_8():
    assert _run("hue_layer_limits([0, 0, 1, 1, 1], [0, 0, 0, 1, 1], ['a', 'a', 'b', 'b', 'b'], bins=2, pthresh=0.1)  # [('a', 1.0, 2.0, 1), ('b', 1.0, 2.0, 1)]") == "[('a', 1.0, 2.0, 1), ('b', 1.0, 2.0, 1)]"

def test_call_9():
    assert _run("hue_layer_limits([0, 0, 1, 1, 1], [0, 0, 0, 1, 1], ['a', 'a', 'b', 'b', 'b'], bins=2, pthresh=0.5, common_norm=False)  # [('a', 2.0, None, 0), ('b', 2.0, None, 0)]") == "[('a', 2.0, None, 0), ('b', 2.0, None, 0)]"

def test_call_10():
    assert _run("hue_layer_limits([0, 0, 1, 1, 1, 9], [0, 0, 0, 1, 1, 9], ['b', 'b', 'a', 'a', 'a', None], bins=2)  # [('b', 0.0, 2.0, 1), ('a', 0.0, 2.0, 2)]") == "[('b', 0.0, 2.0, 1), ('a', 0.0, 2.0, 2)]"

def test_call_11():
    assert _run("densest_cells([0, 1, 1, 1], [5, 5, 5, 6], ['a', 'a', 'a', 'a'], bins=2)  # [('a', 0.75, 5.25, 2)]") == "[('a', 0.75, 5.25, 2)]"

def test_call_12():
    assert _run("densest_cells([0, 0, 1, 1, 1], [0, 0, 0, 1, 1], ['a', 'a', 'b', 'b', 'b'], bins=2)  # [('a', 0.25, 0.25, 2), ('b', 0.75, 0.75, 2)]") == "[('a', 0.25, 0.25, 2), ('b', 0.75, 0.75, 2)]"

def test_call_13():
    assert _run("densest_cells(['v', 'u', 'u', 'u'], [0, 0, 0, 1], ['h', 'h', 'h', 'h'], bins=2)  # [('h', 1.0, 0.25, 2)]") == "[('h', 1.0, 0.25, 2)]"
