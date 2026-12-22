import importlib

_mod = importlib.import_module('seaborn.bivariate_layers')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'import numpy as np\nimport pandas as pd\nfrom matplotlib.figure import Figure\nfrom seaborn._statistics import Histogram\nfrom seaborn.bivariate_hues import hue_legend_entries\nfrom seaborn.distributions import _DistributionPlotter\nfrom seaborn.utils import _get_transform_functions\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run('drawn_hue_layers([0, 1, 1, 2], [0, 0, 1, 1], ["b", "a", "b", "a"])  # [(\'b\', \'#1f77b4\'), (\'a\', \'#ff7f0e\')]') == "[('b', '#1f77b4'), ('a', '#ff7f0e')]"

def test_call_1():
    assert _run('drawn_hue_layers([0, 1, 1, 2], [0, 0, 1, 1], ["b", "a", "b", "a"], order=["a", "c", "b"])  # [(\'a\', \'#1f77b4\'), (\'b\', \'#2ca02c\')]') == "[('a', '#1f77b4'), ('b', '#2ca02c')]"

def test_call_2():
    assert _run('drawn_hue_layers([0, None, 2], [0, 1, 1], ["a", "b", "a"])  # [(\'a\', \'#1f77b4\')]') == "[('a', '#1f77b4')]"

def test_call_3():
    assert _run('drawn_hue_layers([0, 1, 1, 2], [0, 0, 1, 1], ["b", "a", "b", "a"], palette={"a": "red", "b": "blue"})  # [(\'b\', \'#0000ff\'), (\'a\', \'#ff0000\')]') == "[('b', '#0000ff'), ('a', '#ff0000')]"

def test_call_4():
    assert _run('layer_norm_limits([0, 0, 0, 1], [0, 0, 0, 0], ["a", "a", "b", "b"], discrete=True)  # [(\'a\', 0.0, 3.0, 1), (\'b\', 0.0, 3.0, 2)]') == "[('a', 0.0, 3.0, 1), ('b', 0.0, 3.0, 2)]"

def test_call_5():
    assert _run('layer_norm_limits([0, 0, 0, 1], [0, 0, 0, 0], ["a", "a", "b", "b"], discrete=True, common_norm=False)  # [(\'a\', 0.0, None, 1), (\'b\', 0.0, None, 2)]') == "[('a', 0.0, None, 1), ('b', 0.0, None, 2)]"

def test_call_6():
    assert _run('layer_norm_limits([0, 0, 0, 1], [0, 0, 0, 0], ["a", "a", "b", "b"], discrete=True, pthresh=0.2)  # [(\'a\', 1.0, 3.0, 1), (\'b\', 1.0, 3.0, 0)]') == "[('a', 1.0, 3.0, 1), ('b', 1.0, 3.0, 0)]"

def test_call_7():
    assert _run('layer_norm_limits([0, 0, 0, 1], [0, 0, 0, 0], ["a", "a", "b", "b"], discrete=True, stat="probability")  # [(\'a\', 0.0, 0.75, 1), (\'b\', 0.0, 0.75, 2)]') == "[('a', 0.0, 0.75, 1), ('b', 0.0, 0.75, 2)]"

def test_call_8():
    assert _run('layer_norm_limits([0, 0, 0, 1], [0, 0, 0, 0], ["a", "a", "b", "b"], discrete=True, order=["b"])  # [(\'b\', 0.0, 3.0, 2)]') == "[('b', 0.0, 3.0, 2)]"

def test_call_9():
    assert _run('visible_cell_centers([1, 0, 2], [0, 1, 1], ["a", "a", "b"], "a", discrete=True)  # [(1.0, 0.0), (0.0, 1.0)]') == '[(1.0, 0.0), (0.0, 1.0)]'

def test_call_10():
    assert _run('visible_cell_centers([1, 0, 2], [0, 1, 1], ["a", "a", "b"], "b", discrete=True)  # [(2.0, 1.0)]') == '[(2.0, 1.0)]'

def test_call_11():
    assert _run('visible_cell_centers([0, 1, 1, 2], [0, 0, 1, 1], ["b", "a", "b", "a"], "c", order=["a", "c", "b"], discrete=True)  # []') == '[]'

def test_call_12():
    assert _run('visible_cell_centers([1, 10, 50], [0, 0, 1], ["a", "a", "a"], "a", binwidth=1, binrange=((0, 2), (0, 1)), log_scale=(True, False))  # [(5.5, 0.5), (55.0, 0.5)]') == '[(5.500000000000001, 0.5), (55.00000000000002, 0.5)]'

def test_call_13():
    assert _run('visible_cell_centers([1, 10, 50], [0, 0, 1], ["a", "a", "a"], "a", binwidth=1, binrange=((0, 2), (0, 1)), log_scale=(True, False), thresh=1)  # [(55.0, 0.5)]') == '[(55.00000000000002, 0.5)]'
