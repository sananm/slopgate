import importlib

_mod = importlib.import_module('sympy.polys.sturmprofile')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'from sympy.polys.domains import ZZ, QQ\nfrom sympy.polys.densebasic import dup_LC, dup_degree, dup_convert\nfrom sympy.polys.densetools import dup_integrate, dup_eval, dup_sign_variations\nfrom sympy.polys.rootisolation import dup_sturm, dup_count_real_roots\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run('sturm_variation_profile([1, 0, -1], [-1, 0, 1], ZZ)  # -> [2, 1, 1, 0, 0]') == '[2, 1, 1, 0, 0]'

def test_call_1():
    assert _run('sturm_variation_profile([1, 0, -3, 2], [-2, 0, 1], ZZ)  # -> [2, 1, 1, 0, 0]') == '[2, 1, 1, 0, 0]'

def test_call_2():
    assert _run('sturm_variation_profile([1, 0, 1], [0], ZZ)  # -> [1, 1, 1]') == '[1, 1, 1]'

def test_call_3():
    assert _run('sturm_variation_profile([], [1], QQ)  # -> [0, 0, 0]') == '[0, 0, 0]'

def test_call_4():
    assert _run('antiderivative_root_counts([1, 0, -1], [0, 1, 2], ZZ)  # -> [2, 3, 3]') == '[2, 3, 3]'

def test_call_5():
    assert _run('antiderivative_root_counts([3, 0, 1], [0, 1, 2], ZZ)  # -> [0, 1, 1]') == '[0, 1, 1]'

def test_call_6():
    assert _run('antiderivative_root_counts([1, -1], [1, 2, 3], ZZ)  # -> [2, 2, 2]') == '[2, 2, 2]'

def test_call_7():
    assert _run('antiderivative_root_counts([], [1], ZZ)  # -> [0]') == '[0]'

def test_call_8():
    assert _run('root_counts_by_interval([1, 0, -3, 2], [1], ZZ)  # -> [2, 0]') == '[2, 0]'

def test_call_9():
    assert _run('root_counts_by_interval([1, 0, -3, 2], [-2, 1], ZZ)  # -> [1, 1, 0]') == '[1, 1, 0]'

def test_call_10():
    assert _run('root_counts_by_interval([1, 0, -1], [-1, 1], ZZ)  # -> [1, 1, 0]') == '[1, 1, 0]'

def test_call_11():
    assert _run('root_counts_by_interval([1, 0, 1], [0], ZZ)  # -> [0, 0]') == '[0, 0]'

def test_call_12():
    assert _run('root_counts_by_interval([], [0, 2], ZZ)  # -> [0, 0, 0]') == '[0, 0, 0]'
