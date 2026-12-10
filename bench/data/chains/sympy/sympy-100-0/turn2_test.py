import importlib

_mod = importlib.import_module('sympy.polys.rootmultiplicity')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'from fractions import Fraction\nfrom sympy.polys.domains import ZZ, QQ\nfrom sympy.polys.densebasic import dup_degree\nfrom sympy.polys.densearith import dup_quo\nfrom sympy.polys.densetools import dup_clear_denoms\nfrom sympy.polys.sqfreetools import dup_sqf_part\nfrom sympy.polys.rootisolation import dup_root_upper_bound, dup_root_lower_bound\nfrom sympy.polys.sturmprofile import root_counts_by_interval, sturm_variation_profile\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run('positive_root_bounds([1, 0, -4], ZZ)  # -> (Fraction(1, 1), Fraction(4, 1))') == '(Fraction(1, 1), Fraction(4, 1))'

def test_call_1():
    assert _run('positive_root_bounds([1, -4, 4], ZZ)  # -> (Fraction(1, 2), Fraction(8, 1))') == '(Fraction(1, 2), Fraction(8, 1))'

def test_call_2():
    assert _run('positive_root_bounds([1, 3, 2], ZZ)  # -> None') == 'None'

def test_call_3():
    assert _run('positive_root_bounds([QQ(1, 2), QQ(0), QQ(-2)], QQ)  # -> (Fraction(1, 1), Fraction(4, 1))') == '(Fraction(1, 1), Fraction(4, 1))'

def test_call_4():
    assert _run('positive_root_bounds([-2, 0, 8, 0], ZZ)  # -> (Fraction(1, 1), Fraction(4, 1))') == '(Fraction(1, 1), Fraction(4, 1))'

def test_call_5():
    assert _run('positive_root_bounds([], ZZ)  # -> None') == 'None'

def test_call_6():
    assert _run('multiplicity_counts_by_interval([1, -4, 4], [0], ZZ)  # -> [0, 2]') == '[0, 2]'

def test_call_7():
    assert _run('multiplicity_counts_by_interval([1, -1, 0, 0], [0, 1], ZZ)  # -> [2, 1, 0]') == '[2, 1, 0]'

def test_call_8():
    assert _run('multiplicity_counts_by_interval([], [1, 2], ZZ)  # -> [0, 0, 0]') == '[0, 0, 0]'

def test_call_9():
    assert _run('multiplicity_counts_by_interval([QQ(1, 2), QQ(-1), QQ(1, 2)], [], QQ)  # -> [2]') == '[2]'

def test_call_10():
    assert _run('real_multiplicity_layers([1, -1, 0, 0], ZZ)  # -> [2, 1]') == '[2, 1]'

def test_call_11():
    assert _run('real_multiplicity_layers([1, 0, 2, 0, 1], ZZ)  # -> [0, 0]') == '[0, 0]'

def test_call_12():
    assert _run('real_multiplicity_layers([-1, 2, -1], ZZ)  # -> [1, 1]') == '[1, 1]'

def test_call_13():
    assert _run('real_multiplicity_layers([7], ZZ)  # -> []') == '[]'
