import importlib

_mod = importlib.import_module('seaborn.point_styles')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'import warnings\nfrom types import SimpleNamespace\nimport numpy as np\nfrom seaborn._core.typing import default\nfrom seaborn.categorical import _CategoricalPlotter\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run("map_hue_styles(['a', 'b', 'c'], markers=['o', 's'])  # [('a', 'o', '-'), ('b', 's', '-'), ('c', None, '-')]") == "[('a', 'o', '-'), ('b', 's', '-'), ('c', None, '-')]"

def test_call_1():
    assert _run("map_hue_styles(None, plot_kws={'marker': 'D'})  # [(None, 'D', '-')]") == "[(None, 'D', '-')]"

def test_call_2():
    assert _run("map_hue_styles(['x', 'y'], markers=('o', '^'))  # [('x', ('o', '^'), '-'), ('y', ('o', '^'), '-')]") == "[('x', ('o', '^'), '-'), ('y', ('o', '^'), '-')]"

def test_call_3():
    assert _run("map_hue_styles(['x'], linestyles='--', plot_kws={'linestyle': ':'})  # [('x', 'o', '--')]") == "[('x', 'o', '--')]"

def test_call_4():
    assert _run("dodge_offsets(['a', 'b', 'c'])  # [-0.0375, 0.0, 0.0375]") == '[-0.0375, 0.0, 0.0375]'

def test_call_5():
    assert _run("dodge_offsets(['a', 'b', 'c', 'd'])  # [-0.05, -0.0167, 0.0167, 0.05]") == '[-0.05, -0.0167, 0.0167, 0.05]'

def test_call_6():
    assert _run("dodge_offsets(['a', 'b'], positions=[10, 20, 40], dodge=0.4)  # [-2.0, 2.0]") == '[-2.0, 2.0]'

def test_call_7():
    assert _run("dodge_offsets(['a'])  # [0.0]") == '[0.0]'

def test_call_8():
    assert _run("dodge_offsets(['a', 'b'], dodge=False)  # [0.0, 0.0]") == '[0.0, 0.0]'

def test_call_9():
    assert _run("complement_gray(['white', '#808080'])  # (0.3012, 0.3012, 0.3012)") == '(0.3012, 0.3012, 0.3012)'

def test_call_10():
    assert _run("complement_gray(base_color='white')  # (0.6, 0.6, 0.6)") == '(0.6, 0.6, 0.6)'

def test_call_11():
    assert _run('complement_gray()  # None') == 'None'

def test_call_12():
    assert _run("complement_gray(['red'], base_color='black', color='gray')  # (0.3, 0.3, 0.3)") == '(0.3, 0.3, 0.3)'

def test_call_13():
    assert _run("complement_gray(['red'], color='k')  # 'k'") == "'k'"
