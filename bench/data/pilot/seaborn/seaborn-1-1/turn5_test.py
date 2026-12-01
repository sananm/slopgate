import importlib

_mod = importlib.import_module('seaborn.pointplot_legacy')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'import re\nimport warnings\nfrom types import SimpleNamespace\nimport numpy as np\nfrom seaborn._core.typing import default, deprecated\nfrom seaborn.categorical import _CategoricalPlotter\nfrom seaborn.pointplot_spec import modern_kwargs\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run("modernize_pointplot()  # {'plot_kws': {}, 'err_kws': {}, 'capsize': 0.0}") == "{'plot_kws': {}, 'err_kws': {}, 'capsize': 0.0}"

def test_call_1():
    assert _run("modernize_pointplot(scale=2, plot_kws={'linewidth': 1, 'alpha': 0.5})  # {'plot_kws': {'alpha': 0.5, 'linewidth': 5.4, 'markeredgewidth': 4.05, 'markersize': 10.8}, 'err_kws': {}, 'capsize': 0.0}") == "{'plot_kws': {'alpha': 0.5, 'linewidth': 5.4, 'markeredgewidth': 4.05, 'markersize': 10.8}, 'err_kws': {}, 'capsize': 0.0}"

def test_call_2():
    assert _run("modernize_pointplot(join=False, plot_kws={'linestyle': '--', 'marker': 's'})  # {'plot_kws': {'linestyle': '', 'marker': 's'}, 'err_kws': {}, 'capsize': 0.0}") == "{'plot_kws': {'linestyle': '', 'marker': 's'}, 'err_kws': {}, 'capsize': 0.0}"

def test_call_3():
    assert _run("modernize_pointplot(join=True, plot_kws={'linestyle': '--'})  # {'plot_kws': {'linestyle': '--'}, 'err_kws': {}, 'capsize': 0.0}") == "{'plot_kws': {'linestyle': '--'}, 'err_kws': {}, 'capsize': 0.0}"

def test_call_4():
    assert _run("modernize_pointplot(errcolor=None, errwidth=3, capsize=None, err_kws={'color': 'k', 'linewidth': 1})  # {'plot_kws': {}, 'err_kws': {'color': 'k', 'linewidth': 3.0}, 'capsize': 0.0}") == "{'plot_kws': {}, 'err_kws': {'color': 'k', 'linewidth': 3.0}, 'capsize': 0.0}"

def test_call_5():
    assert _run("modernize_pointplot(errcolor='red', capsize=0.2, err_kws={'color': 'k'})  # {'plot_kws': {}, 'err_kws': {'color': 'red'}, 'capsize': 0.2}") == "{'plot_kws': {}, 'err_kws': {'color': 'red'}, 'capsize': 0.2}"

def test_call_6():
    assert _run("violin_norm_args()  # ('area', False, ())") == "('area', False, ())"

def test_call_7():
    assert _run("violin_norm_args(scale='count', scale_hue=True)  # ('count', True, ('scale', 'scale_hue'))") == "('count', True, ('scale', 'scale_hue'))"

def test_call_8():
    assert _run("violin_norm_args(scale_hue=False, common_norm=True)  # ('area', False, ('scale_hue',))") == "('area', False, ('scale_hue',))"

def test_call_9():
    assert _run("hue_error_styles(['a', 'b', 'c'], palette=['red', 'blue', 'red'], markers=['o', 's'])  # [('a', 'o', '-', (0.3, 0.3, 0.3)), ('b', 's', '-', (0.3, 0.3, 0.3)), ('c', None, '-', (0.3, 0.3, 0.3))]") == "[('a', 'o', '-', (0.3, 0.3, 0.3)), ('b', 's', '-', (0.3, 0.3, 0.3)), ('c', None, '-', (0.3, 0.3, 0.3))]"

def test_call_10():
    assert _run("hue_error_styles(None, color='black', plot_kws={'marker': '^', 'linestyle': ':'})  # [(None, '^', ':', (0.0, 0.0, 0.0))]") == "[(None, '^', ':', (0.0, 0.0, 0.0))]"

def test_call_11():
    assert _run("hue_error_styles(['x', 'y'], palette={'x': 'white', 'y': 'navy'}, linestyles=('--', ':'), errcolor='gray')  # [('x', 'o', ('--', ':'), (0.1506, 0.1506, 0.1506)), ('y', 'o', ('--', ':'), (0.1506, 0.1506, 0.1506))]") == "[('x', 'o', ('--', ':'), (0.1506, 0.1506, 0.1506)), ('y', 'o', ('--', ':'), (0.1506, 0.1506, 0.1506))]"

def test_call_12():
    assert _run("hue_error_styles(['x'], palette=['blue'], errcolor='C1')  # [('x', 'o', '-', 'C1')]") == "[('x', 'o', '-', 'C1')]"

def test_call_13():
    assert _run("hue_error_styles(['x', 'y'], errcolor=None)  # [('x', 'o', '-', None), ('y', 'o', '-', None)]") == "[('x', 'o', '-', None), ('y', 'o', '-', None)]"
