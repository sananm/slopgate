import importlib

_mod = importlib.import_module('seaborn.pointplot_layout')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'import warnings\nimport numpy as np\nimport matplotlib as mpl\nfrom seaborn._core.typing import default, deprecated\nfrom seaborn.categorical import _CategoricalPlotter, normalize_kwargs\nfrom seaborn.point_styles import map_hue_styles, dodge_offsets\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run("resolved_line_kws()  # -> [('linewidth', 2.7), ('markeredgewidth', 2.025), ('markersize', 6.7679)]") == "[('linewidth', 2.7), ('markeredgewidth', 2.025), ('markersize', 6.7679)]"

def test_call_1():
    assert _run("resolved_line_kws(scale=2)  # -> [('linewidth', 5.4), ('markeredgewidth', 4.05), ('markersize', 10.8)]") == "[('linewidth', 5.4), ('markeredgewidth', 4.05), ('markersize', 10.8)]"

def test_call_2():
    assert _run("resolved_line_kws(join=False, plot_kws={'lw': 1})  # -> [('linewidth', 1.0), ('markeredgewidth', 0.75), ('markersize', 2.5066)]") == "[('linewidth', 1.0), ('markeredgewidth', 0.75), ('markersize', 2.5066)]"

def test_call_3():
    assert _run("resolved_line_kws(plot_kws={'c': 'red', 'alpha': 0.5, 'marker': 's'})  # -> [('alpha', 0.5), ('color', 'red'), ('linewidth', 2.7), ('markeredgewidth', 2.025), ('markersize', 6.7679)]") == "[('alpha', 0.5), ('color', 'red'), ('linewidth', 2.7), ('markeredgewidth', 2.025), ('markersize', 6.7679)]"

def test_call_4():
    assert _run("hue_line_styles(['a', 'b'], join=False)  # -> [('a', 'o', ''), ('b', 'o', '')]") == "[('a', 'o', ''), ('b', 'o', '')]"

def test_call_5():
    assert _run("hue_line_styles(['a', 'b', 'c'], markers=['^', 's'], plot_kws={'ls': ':'})  # -> [('a', '^', ':'), ('b', 's', ':'), ('c', None, ':')]") == "[('a', '^', ':'), ('b', 's', ':'), ('c', None, ':')]"

def test_call_6():
    assert _run("hue_line_styles(None, linestyles='--', join=False)  # -> [(None, 'o', '--')]") == "[(None, 'o', '--')]"

def test_call_7():
    assert _run("hue_line_styles(['x', 'y'], linestyles=['-', '--'], plot_kws={'marker': 'D'})  # -> [('x', 'D', '-'), ('y', 'D', '--')]") == "[('x', 'D', '-'), ('y', 'D', '--')]"

def test_call_8():
    assert _run("dodged_positions(['a', 'b'], [0, 1, 2])  # -> [('a', (-0.025, 0.975, 1.975)), ('b', (0.025, 1.025, 2.025))]") == "[('a', (-0.025, 0.975, 1.975)), ('b', (0.025, 1.025, 2.025))]"

def test_call_9():
    assert _run("dodged_positions(['a', 'b', 'c'], [0, 2, 4], dodge=0.4)  # -> [('a', (-0.4, 1.6, 3.6)), ('b', (0.0, 2.0, 4.0)), ('c', (0.4, 2.4, 4.4))]") == "[('a', (-0.4, 1.6, 3.6)), ('b', (0.0, 2.0, 4.0)), ('c', (0.4, 2.4, 4.4))]"

def test_call_10():
    assert _run("dodged_positions(['a', 'b'], [1, 10, 100], dodge=0.5, log_scale=True)  # -> [('a', (0.5623, 5.6234, 56.2341)), ('b', (1.7783, 17.7828, 177.8279))]") == "[('a', (0.5623, 5.6234, 56.2341)), ('b', (1.7783, 17.7828, 177.8279))]"

def test_call_11():
    assert _run("dodged_positions(['x', 'y'], [2, 8], dodge=1, log_scale=2)  # -> [('x', (1.0, 4.0)), ('y', (4.0, 16.0))]") == "[('x', (1.0, 4.0)), ('y', (4.0, 16.0))]"

def test_call_12():
    assert _run("dodged_positions(['only'], [0, 1])  # -> [('only', (0.0, 1.0))]") == "[('only', (0.0, 1.0))]"

def test_call_13():
    assert _run("dodged_positions(['a', 'b'], [5], dodge=False)  # -> [('a', (5.0,)), ('b', (5.0,))]") == "[('a', (5.0,)), ('b', (5.0,))]"
