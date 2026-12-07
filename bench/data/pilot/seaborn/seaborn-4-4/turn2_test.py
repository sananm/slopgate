import importlib

_mod = importlib.import_module('seaborn.bivariate_norms')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'import numpy as np\nimport pandas as pd\nfrom seaborn.bivariate_levels import iso_proportion_levels\nfrom seaborn.distributions import _DistributionPlotter\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run('level_mass_fractions([[1, 2], [3, 4]], levels=[0.2, 0.5, 0.8]) == [0.9, 0.7, 0.4]') == 'True'

def test_call_1():
    assert _run('level_mass_fractions([[1, 2], [3, 4]], levels=3) == [1.0, 0.7, 0.4]') == 'True'

def test_call_2():
    assert _run('level_mass_fractions([[1, 2], [3, 4]], levels=2, thresh=None) == [1.0, 0.4]') == 'True'

def test_call_3():
    assert _run('level_mass_fractions([[0, 0, 5], [1, 0, 4]], levels=[0.3]) == [0.9]') == 'True'

def test_call_4():
    assert _run("layer_color_limits({'a': ([[1, 2], [3, 4]], 10), 'b': ([[0, 0], [0, 8]], 8)}) == [('a', 0.0, 8.0, 4), ('b', 0.0, 8.0, 1)]") == 'True'

def test_call_5():
    assert _run("layer_color_limits({'a': ([[1, 2], [3, 4]], 10), 'b': ([[0, 0], [0, 8]], 8)}, pthresh=0.2, pmax=0.5) == [('a', 3.0, 4.0, 1), ('b', 3.0, 4.0, 1)]") == 'True'

def test_call_6():
    assert _run("layer_color_limits({'a': ([[1, 2], [3, 4]], 10), 'b': ([[0, 0], [0, 8]], 8)}, pthresh=0.2, common_norm=False) == [('a', 2.0, None, 2), ('b', 8.0, None, 0)]") == 'True'

def test_call_7():
    assert _run("layer_color_limits({'a': ([[1, 2], [3, 4]], 10), 'b': ([[0, 0], [0, 8]], 8)}, pthresh=0, pmax=0.5, common_norm=False) == [('a', 0.0, 3.0, 4), ('b', 0.0, 8.0, 1)]") == 'True'

def test_call_8():
    assert _run("layer_color_limits({'a': ([[1, 2], [3, 4]], 10), 'b': ([[0, 0], [0, 8]], 8)}, thresh=2, stat='density') == [('a', 2.0, 8.0, 1), ('b', 2.0, 8.0, 1)]") == 'True'

def test_call_9():
    assert _run("layer_color_limits({'a': ([[1, 2], [3, 4]], 10), 'b': ([[0, 0], [0, 8]], 8)}, thresh=2) == [('a', 2.0, 8.0, 2), ('b', 2.0, 8.0, 1)]") == 'True'

def test_call_10():
    assert _run("layer_color_limits({'a': ([[1, 2], [3, 4]], 10)}, thresh=None) == [('a', None, 4.0, 4)]") == 'True'

def test_call_11():
    assert _run("discrete_axes([1, 2, 3], ['a', 'b', 'c']) == (False, True)") == 'True'

def test_call_12():
    assert _run('discrete_axes([True, False, True], [0.5, 1.5, 2.5]) == (False, False)') == 'True'

def test_call_13():
    assert _run("discrete_axes([1, 'a', 2], [float('nan'), float('nan'), float('nan')]) == (True, False)") == 'True'
