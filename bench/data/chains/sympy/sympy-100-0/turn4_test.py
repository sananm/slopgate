import importlib

_mod = importlib.import_module('sympy.polys.sqfcontent')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'from fractions import Fraction\nfrom sympy.polys.domains import ZZ, QQ\nfrom sympy.polys.densebasic import dup_degree, dup_LC, dup_strip\nfrom sympy.polys.densearith import dup_mul, dup_pow, dup_mul_ground\nfrom sympy.polys.densetools import dup_diff\nfrom sympy.polys.euclidtools import dup_inner_gcd\nfrom sympy.polys.sqfreetools import dup_sqf_list, dup_sqf_list_include, dup_sqf_part\nfrom sympy.polys.sqfsignature import derivative_shared_root_counts\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run('folded_content([2, 2, -2, -2], ZZ)  # (2, True)') == '(2, True)'

def test_call_1():
    assert _run('folded_content([-2, -4, -2], ZZ)  # (-2, False)') == '(-2, False)'

def test_call_2():
    assert _run('folded_content([QQ(1,2), 0, QQ(-1,2)], QQ)  # (Fraction(1, 2), True)') == '(Fraction(1, 2), True)'

def test_call_3():
    assert _run('folded_content([5], ZZ)  # (5, False)') == '(5, False)'

def test_call_4():
    assert _run('folded_content([], ZZ)  # (0, False)') == '(0, False)'

def test_call_5():
    assert _run('rebuild_from_sqf([2, 2, -2, -2], ZZ)  # [(1, 1, 2), (1, 2, 1)]') == '[(1, 1, 2), (1, 2, 1)]'

def test_call_6():
    assert _run('rebuild_from_sqf([-2, -4, -2], ZZ)  # [(0, 1, -2), (1, 2, 1)]') == '[(0, 1, -2), (1, 2, 1)]'

def test_call_7():
    assert _run('rebuild_from_sqf([QQ(1,2), 0, QQ(-1,2)], QQ)  # [(2, 1, Fraction(1, 2))]') == '[(2, 1, Fraction(1, 2))]'

def test_call_8():
    assert _run('rebuild_from_sqf([], ZZ)  # [(-1, 1, 0)]') == '[(-1, 1, 0)]'

def test_call_9():
    assert _run('cofactor_root_split([1, 0, -3, 2], [0, 1, 2, 3, 4], ZZ)  # [(2, 2, 0), (1, 1, 1), (0, 0, 2), (0, 0, 2), (2, 2, 0)]') == '[(2, 2, 0), (1, 1, 1), (0, 0, 2), (0, 0, 2), (2, 2, 0)]'

def test_call_10():
    assert _run('cofactor_root_split([QQ(1,2), QQ(-1), QQ(1,2)], [1, 2], QQ)  # [(1, 1, 0), (0, 0, 1)]') == '[(1, 1, 0), (0, 0, 1)]'

def test_call_11():
    assert _run('cofactor_root_split([], [1], ZZ)  # [(0, -1, -1)]') == '[(0, -1, -1)]'
