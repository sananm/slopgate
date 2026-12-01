import importlib

_mod = importlib.import_module('seaborn.pointplot_spec')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'import warnings\nimport numpy as np\nfrom seaborn._core.typing import default, deprecated\nfrom seaborn.categorical import _CategoricalPlotter\nfrom seaborn.pointplot_layout import resolved_line_kws, hue_line_styles\nfrom seaborn.pointplot_errbars import errorbar_kws, errbar_colors\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run("modern_kwargs()  # {'plot_kws': {}, 'err_kws': {}, 'capsize': 0.0}") == "{'plot_kws': {}, 'err_kws': {}, 'capsize': 0.0}"

def test_call_1():
    assert _run("modern_kwargs(scale=2, join=False)  # {'plot_kws': {'linestyle': '', 'linewidth': 5.4, 'markeredgewidth': 4.05, 'markersize': 10.8}, 'err_kws': {}, 'capsize': 0.0}") == "{'plot_kws': {'linestyle': '', 'linewidth': 5.4, 'markeredgewidth': 4.05, 'markersize': 10.8}, 'err_kws': {}, 'capsize': 0.0}"

def test_call_2():
    assert _run("modern_kwargs(join=True, errcolor='k', errwidth=1, capsize=None)  # {'plot_kws': {}, 'err_kws': {'color': 'k', 'linewidth': 1.0}, 'capsize': 0.0}") == "{'plot_kws': {}, 'err_kws': {'color': 'k', 'linewidth': 1.0}, 'capsize': 0.0}"

def test_call_3():
    assert _run("modern_kwargs(errcolor=None, capsize=0.25)  # {'plot_kws': {}, 'err_kws': {}, 'capsize': 0.25}") == "{'plot_kws': {}, 'err_kws': {}, 'capsize': 0.25}"

def test_call_4():
    assert _run("hue_point_specs(None)  # [(None, (('linestyle', '-'), ('linewidth', 2.7), ('marker', 'o'), ('markeredgewidth', 2.025), ('markersize', 6.7679)))]") == "[(None, (('linestyle', '-'), ('linewidth', 2.7), ('marker', 'o'), ('markeredgewidth', 2.025), ('markersize', 6.7679)))]"

def test_call_5():
    assert _run("hue_point_specs(['a', 'b'], palette=['red', 'blue'], markers=['o', 's'], join=False)  # [('a', (('color', (1.0, 0.0, 0.0)), ('linestyle', ''), ('linewidth', 2.7), ('marker', 'o'), ('markeredgewidth', 2.025), ('markersize', 6.7679))), ('b', (('color', (0.0, 0.0, 1.0)), ('linestyle', ''), ('linewidth', 2.7), ('marker', 's'), ('markeredgewidth', 2.025), ('markersize', 6.7679)))]") == "[('a', (('color', (1.0, 0.0, 0.0)), ('linestyle', ''), ('linewidth', 2.7), ('marker', 'o'), ('markeredgewidth', 2.025), ('markersize', 6.7679))), ('b', (('color', (0.0, 0.0, 1.0)), ('linestyle', ''), ('linewidth', 2.7), ('marker', 's'), ('markeredgewidth', 2.025), ('markersize', 6.7679)))]"

def test_call_6():
    assert _run("hue_point_specs(['x', 'y', 'z'], color='#1f77b4', linestyles=['--'], plot_kws={'lw': 1, 'marker': 'D'})  # [('x', (('color', (0.1216, 0.4667, 0.7059)), ('linestyle', '--'), ('linewidth', 1.0), ('marker', 'D'), ('markeredgewidth', 0.75), ('markersize', 2.5066))), ('y', (('color', (0.1216, 0.4667, 0.7059)), ('linestyle', None), ('linewidth', 1.0), ('marker', 'D'), ('markeredgewidth', 0.75), ('markersize', 2.5066))), ('z', (('color', (0.1216, 0.4667, 0.7059)), ('linestyle', None), ('linewidth', 1.0), ('marker', 'D'), ('markeredgewidth', 0.75), ('markersize', 2.5066)))]") == "[('x', (('color', (0.1216, 0.4667, 0.7059)), ('linestyle', '--'), ('linewidth', 1.0), ('marker', 'D'), ('markeredgewidth', 0.75), ('markersize', 2.5066))), ('y', (('color', (0.1216, 0.4667, 0.7059)), ('linestyle', None), ('linewidth', 1.0), ('marker', 'D'), ('markeredgewidth', 0.75), ('markersize', 2.5066))), ('z', (('color', (0.1216, 0.4667, 0.7059)), ('linestyle', None), ('linewidth', 1.0), ('marker', 'D'), ('markeredgewidth', 0.75), ('markersize', 2.5066)))]"

def test_call_7():
    assert _run("hue_point_specs(['a', 'b'], palette={'a': 'k', 'b': 'w'}, markers='^', scale=1)  # [('a', (('color', (0.0, 0.0, 0.0)), ('linestyle', '-'), ('linewidth', 2.7), ('marker', '^'), ('markeredgewidth', 2.025), ('markersize', 5.4))), ('b', (('color', (1.0, 1.0, 1.0)), ('linestyle', '-'), ('linewidth', 2.7), ('marker', '^'), ('markeredgewidth', 2.025), ('markersize', 5.4)))]") == "[('a', (('color', (0.0, 0.0, 0.0)), ('linestyle', '-'), ('linewidth', 2.7), ('marker', '^'), ('markeredgewidth', 2.025), ('markersize', 5.4))), ('b', (('color', (1.0, 1.0, 1.0)), ('linestyle', '-'), ('linewidth', 2.7), ('marker', '^'), ('markeredgewidth', 2.025), ('markersize', 5.4)))]"

def test_call_8():
    assert _run("errbar_specs(['a', 'b'], palette=['red', 'blue'])  # (0.0, [('a', (('color', (1.0, 0.0, 0.0)), ('linewidth', 2.7))), ('b', (('color', (0.0, 0.0, 1.0)), ('linewidth', 2.7)))])") == "(0.0, [('a', (('color', (1.0, 0.0, 0.0)), ('linewidth', 2.7))), ('b', (('color', (0.0, 0.0, 1.0)), ('linewidth', 2.7)))])"

def test_call_9():
    assert _run("errbar_specs(['a', 'b'], palette=['red', 'blue'], errcolor='auto', capsize=None)  # (0.0, [('a', (('color', (0.3, 0.3, 0.3)), ('linewidth', 2.7))), ('b', (('color', (0.3, 0.3, 0.3)), ('linewidth', 2.7)))])") == "(0.0, [('a', (('color', (0.3, 0.3, 0.3)), ('linewidth', 2.7))), ('b', (('color', (0.3, 0.3, 0.3)), ('linewidth', 2.7)))])"

def test_call_10():
    assert _run("errbar_specs(None, color='#1f77b4', err_kws={'c': 'k', 'lw': 1}, errwidth=3, capsize=0.1)  # (0.1, [(None, (('color', 'k'), ('linewidth', 3.0)))])") == "(0.1, [(None, (('color', 'k'), ('linewidth', 3.0)))])"

def test_call_11():
    assert _run("errbar_specs(['a'], scale=2, plot_kws={'ls': ':'})  # (0.0, [('a', (('linewidth', 5.4),))])") == "(0.0, [('a', (('linewidth', 5.4),))])"

def test_call_12():
    assert _run("errbar_specs(['a', 'b'], palette={'a': '#ffffff', 'b': '#808080'}, errcolor='gray')  # (0.0, [('a', (('color', (0.3012, 0.3012, 0.3012)), ('linewidth', 2.7))), ('b', (('color', (0.3012, 0.3012, 0.3012)), ('linewidth', 2.7)))])") == "(0.0, [('a', (('color', (0.3012, 0.3012, 0.3012)), ('linewidth', 2.7))), ('b', (('color', (0.3012, 0.3012, 0.3012)), ('linewidth', 2.7)))])"
