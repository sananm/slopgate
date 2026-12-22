import importlib

_mod = importlib.import_module('seaborn.bivariate_hues')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'import numpy as np\nimport pandas as pd\nfrom matplotlib.colors import to_hex, to_rgba\nfrom seaborn._base import categorical_order\nfrom seaborn._statistics import Histogram\nfrom seaborn.bivariate_bins import hue_layer_limits, joint_bin_edges\nfrom seaborn.bivariate_norms import discrete_axes\nfrom seaborn.distributions import _DistributionPlotter\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run("hue_legend_entries([0, 1, 1], [0, 0, 1], ['a', 'a', 'b'], palette='deep')  # [('a', '#4c72b0'), ('b', '#dd8452')]") == "[('a', '#4c72b0'), ('b', '#dd8452')]"

def test_call_1():
    assert _run("hue_legend_entries([0, None, 1], [0, 1, 1], ['a', 'c', 'b'], palette='deep')  # [('a', '#4c72b0'), ('c', '#dd8452'), ('b', '#55a868')]") == "[('a', '#4c72b0'), ('c', '#dd8452'), ('b', '#55a868')]"

def test_call_2():
    assert _run("hue_legend_entries([0, 1, 2], [0, 0, 0], ['a', 'c', 'b'], palette=['red', 'blue'])  # [('a', '#ff0000'), ('c', '#0000ff'), ('b', '#ff0000')]") == "[('a', '#ff0000'), ('c', '#0000ff'), ('b', '#ff0000')]"

def test_call_3():
    assert _run("hue_legend_entries([0, 1, 2, 3], [0, 0, 0, 0], [3, 1, 3, 2], palette='deep')  # [('1', '#4c72b0'), ('2', '#dd8452'), ('3', '#55a868')]") == "[('1', '#4c72b0'), ('2', '#dd8452'), ('3', '#55a868')]"

def test_call_4():
    assert _run("hue_legend_entries([0, 1, 2], [0, 0, 0], ['a', 'a', 'b'], palette='deep', order=['b', 'a'])  # [('b', '#4c72b0'), ('a', '#dd8452')]") == "[('b', '#4c72b0'), ('a', '#dd8452')]"

def test_call_5():
    assert _run("hue_legend_entries([0, 1], [0, 1], ['x', 'y'])  # [('x', '#1f77b4'), ('y', '#ff7f0e')]") == "[('x', '#1f77b4'), ('y', '#ff7f0e')]"

def test_call_6():
    assert _run("hue_layer_styles([0, 0, 0, 1, 1, 2, 0, 2, 2], [0, 0, 0, 1, 1, 0, 1, 1, 1], ['p', 'p', 'p', 'p', 'p', 'p', 'q', 'q', 'q'], palette='deep', discrete=True)  # [('p', '#4c72b0', 0.0, 3.0, 3), ('q', '#dd8452', 0.0, 3.0, 2)]") == "[('p', '#4c72b0', 0.0, 3.0, 3), ('q', '#dd8452', 0.0, 3.0, 2)]"

def test_call_7():
    assert _run("hue_layer_styles([0, 0, 0, 1, 1, 2, 0, 2, 2], [0, 0, 0, 1, 1, 0, 1, 1, 1], ['p', 'p', 'p', 'p', 'p', 'p', 'q', 'q', 'q'], palette='deep', discrete=True, pthresh=0.2)  # [('p', '#4c72b0', 1.0, 3.0, 2), ('q', '#dd8452', 1.0, 3.0, 1)]") == "[('p', '#4c72b0', 1.0, 3.0, 2), ('q', '#dd8452', 1.0, 3.0, 1)]"

def test_call_8():
    assert _run("hue_layer_styles([0, 0, 0, 1, 1, 2, 0, 2, 2], [0, 0, 0, 1, 1, 0, 1, 1, 1], ['p', 'p', 'p', 'p', 'p', 'p', 'q', 'q', 'q'], palette='deep', discrete=True, common_norm=False, pmax=0.5)  # [('p', '#4c72b0', 0.0, 3.0, 3), ('q', '#dd8452', 0.0, 2.0, 2)]") == "[('p', '#4c72b0', 0.0, 3.0, 3), ('q', '#dd8452', 0.0, 2.0, 2)]"

def test_call_9():
    assert _run("hue_layer_styles([0, 0, 0, 1, 1, 2, 0, 2, 2], [0, 0, 0, 1, 1, 0, 1, 1, 1], ['p', 'p', 'p', 'p', 'p', 'p', 'q', 'q', 'q'], palette='deep', discrete=True, thresh=None)  # [('p', '#4c72b0', None, 3.0, 6), ('q', '#dd8452', None, 3.0, 6)]") == "[('p', '#4c72b0', None, 3.0, 6), ('q', '#dd8452', None, 3.0, 6)]"

def test_call_10():
    assert _run("hue_layer_styles([0, None, 1], [0, 1, 1], ['a', 'c', 'b'], palette='deep', discrete=True)  # [('a', '#4c72b0', 0.0, 1.0, 1), ('b', '#55a868', 0.0, 1.0, 1)]") == "[('a', '#4c72b0', 0.0, 1.0, 1), ('b', '#55a868', 0.0, 1.0, 1)]"

def test_call_11():
    assert _run("layer_visibility_grid([0, 0, 0, 1, 1, 2, 0, 2, 2], [0, 0, 0, 1, 1, 0, 1, 1, 1], ['p', 'p', 'p', 'p', 'p', 'p', 'q', 'q', 'q'], 'p', discrete=True)  # [[True, False, True], [False, True, False]]") == '[[True, False, True], [False, True, False]]'

def test_call_12():
    assert _run("layer_visibility_grid([0, 0, 0, 1, 1, 2, 0, 2, 2], [0, 0, 0, 1, 1, 0, 1, 1, 1], ['p', 'p', 'p', 'p', 'p', 'p', 'q', 'q', 'q'], 'q', discrete=True)  # [[False, False, False], [True, False, True]]") == '[[False, False, False], [True, False, True]]'

def test_call_13():
    assert _run("layer_visibility_grid([0, 0, 0, 1, 1, 2, 0, 2, 2], [0, 0, 0, 1, 1, 0, 1, 1, 1], ['p', 'p', 'p', 'p', 'p', 'p', 'q', 'q', 'q'], 'p', discrete=True, pthresh=0.2)  # [[True, False, False], [False, True, False]]") == '[[True, False, False], [False, True, False]]'
