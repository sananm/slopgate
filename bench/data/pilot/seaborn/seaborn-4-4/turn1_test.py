import importlib

_mod = importlib.import_module('seaborn.bivariate_levels')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'import numbers\nimport numpy as np\nfrom matplotlib.colors import to_rgb\nfrom seaborn.distributions import _DistributionPlotter\nfrom seaborn.external import husl\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run('iso_proportion_levels([[1, 2], [3, 4]], levels=3, thresh=0) == [1.0, 3.0, 4.0]') == 'True'

def test_call_1():
    assert _run('iso_proportion_levels([[1, 2], [3, 4]]) == [1.0, 2.0, 2.0, 3.0, 3.0, 3.0, 4.0, 4.0, 4.0, 4.0]') == 'True'

def test_call_2():
    assert _run('iso_proportion_levels([[1, 2], [3, 4]], levels=[0.2, 0.8]) == [2.0, 4.0]') == 'True'

def test_call_3():
    assert _run('iso_proportion_levels([[1, 1], [1, 1]], levels=3, thresh=None) == [1.0, 1.0, 1.0]') == 'True'

def test_call_4():
    assert _run('histogram_color_limits([[0, 1], [2, 7]]) == (0.0, 0.0, 7.0, 3)') == 'True'

def test_call_5():
    assert _run('histogram_color_limits([[0, 1], [2, 7]], pthresh=0.5) == (7.0, 0.0, 7.0, 0)') == 'True'

def test_call_6():
    assert _run('histogram_color_limits([[1, 2], [3, 4]], pthresh=0.25, pmax=0.5) == (2.0, 0.0, 3.0, 2)') == 'True'

def test_call_7():
    assert _run('histogram_color_limits([[1, 2], [3, 4]], thresh=None) == (None, 0.0, 4.0, 4)') == 'True'

def test_call_8():
    assert _run('histogram_color_limits([[0, 0], [0, 5]]) == (0.0, 0.0, 5.0, 1)') == 'True'

def test_call_9():
    assert _run("ramp_profile('#ff0000') == [(80, 74), (69, 95), (57, 99), (46, 84), (35, 54)]") == 'True'

def test_call_10():
    assert _run("ramp_profile('black', 3) == [(80, 0), (57, 0), (35, 0)]") == 'True'

def test_call_11():
    assert _run("ramp_profile('white', 2) == [(80, 0), (35, 0)]") == 'True'
