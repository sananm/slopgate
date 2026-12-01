import importlib

_mod = importlib.import_module('seaborn.pointplot_errbars')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'import re\nimport warnings\nfrom types import SimpleNamespace\nimport numpy as np\nimport matplotlib as mpl\nfrom seaborn._core.typing import default, deprecated\nfrom seaborn.categorical import _CategoricalPlotter, normalize_kwargs\nfrom seaborn.pointplot_layout import resolved_line_kws\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run("errorbar_kws() == ([('linewidth', 2.7)], 0.0)") == 'True'

def test_call_1():
    assert _run("errorbar_kws(err_kws={'lw': 3}, errwidth=1) == ([('linewidth', 1.0)], 0.0)") == 'True'

def test_call_2():
    assert _run("errorbar_kws(err_kws={'c': 'k'}, errcolor='red', capsize=None) == ([('color', 'red'), ('linewidth', 2.7)], 0.0)") == 'True'

def test_call_3():
    assert _run("errorbar_kws(capsize=0.2, scale=2) == ([('linewidth', 5.4)], 0.2)") == 'True'

def test_call_4():
    assert _run("errorbar_kws(err_kws={'alpha': 0.5}, plot_kws={'lw': 2}) == ([('alpha', 0.5), ('linewidth', 2.0)], 0.0)") == 'True'

def test_call_5():
    assert _run("errbar_colors(['a', 'b'], ['red', 'C0']) == [('a', (1.0, 0.0, 0.0)), ('b', (0.1216, 0.4667, 0.7059))]") == 'True'

def test_call_6():
    assert _run("errbar_colors(['a', 'b'], ['red', 'C0'], errcolor='auto') == [('a', (0.2482, 0.2482, 0.2482)), ('b', (0.2482, 0.2482, 0.2482))]") == 'True'

def test_call_7():
    assert _run("errbar_colors(None, color='white', errcolor=None) == [(None, (0.6, 0.6, 0.6))]") == 'True'

def test_call_8():
    assert _run("errbar_colors(['x'], ['yellow'], color='black', errcolor='gray') == [('x', (0.3, 0.3, 0.3))]") == 'True'

def test_call_9():
    assert _run("errbar_colors(['a', 'b'], {'a': 'red', 'b': 'blue'}, errcolor='k') == [('a', 'k'), ('b', 'k')]") == 'True'

def test_call_10():
    assert _run("errbar_colors(None, errcolor='auto') == [(None, None)]") == 'True'

def test_call_11():
    assert _run('deprecation_report() == []') == 'True'

def test_call_12():
    assert _run("deprecation_report(scale=1, join=True, errwidth=2, capsize=None) == [('scale', 'UserWarning'), ('join', 'UserWarning'), ('errwidth', 'FutureWarning'), ('capsize', 'FutureWarning')]") == 'True'

def test_call_13():
    assert _run("deprecation_report(join=False, errcolor='gray') == [('join', 'UserWarning'), ('errcolor', 'FutureWarning')]") == 'True'
