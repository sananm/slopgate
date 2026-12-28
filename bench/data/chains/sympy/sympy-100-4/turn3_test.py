import importlib

_mod = importlib.import_module('sympy.polys.gaussian_rational_factor')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'from fractions import Fraction\nfrom sympy.polys.domains import QQ, ZZ_I, QQ_I\nfrom sympy.polys.densebasic import dmp_convert, dmp_ground_LC\nfrom sympy.polys.densearith import dmp_mul_ground\nfrom sympy.polys.densetools import dmp_clear_denoms\nfrom sympy.polys.factortools import dmp_qq_i_factor\nfrom sympy.polys.gaussian_ground_content import gaussian_factor_list\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run('gaussian_rational_factor_list([2, 1], 0)  # ((Fraction(2, 1), Fraction(0, 1)), [([(Fraction(1, 1), Fraction(0, 1)), (Fraction(1, 2), Fraction(0, 1))], 1)])') == '((Fraction(2, 1), Fraction(0, 1)), [([(Fraction(1, 1), Fraction(0, 1)), (Fraction(1, 2), Fraction(0, 1))], 1)])'

def test_call_1():
    assert _run('gaussian_rational_factor_list([1, 0, 1], 0)  # ((Fraction(1, 1), Fraction(0, 1)), [([(Fraction(1, 1), Fraction(0, 1)), (Fraction(0, 1), Fraction(-1, 1))], 1), ([(Fraction(1, 1), Fraction(0, 1)), (Fraction(0, 1), Fraction(1, 1))], 1)])') == '((Fraction(1, 1), Fraction(0, 1)), [([(Fraction(1, 1), Fraction(0, 1)), (Fraction(0, 1), Fraction(-1, 1))], 1), ([(Fraction(1, 1), Fraction(0, 1)), (Fraction(0, 1), Fraction(1, 1))], 1)])'

def test_call_2():
    assert _run('gaussian_rational_factor_list([4, 4, 1], 0)  # ((Fraction(4, 1), Fraction(0, 1)), [([(Fraction(1, 1), Fraction(0, 1)), (Fraction(1, 2), Fraction(0, 1))], 2)])') == '((Fraction(4, 1), Fraction(0, 1)), [([(Fraction(1, 1), Fraction(0, 1)), (Fraction(1, 2), Fraction(0, 1))], 2)])'

def test_call_3():
    assert _run('gaussian_rational_factor_list([1, 0, 0], 0)  # ((Fraction(1, 1), Fraction(0, 1)), [([(Fraction(1, 1), Fraction(0, 1)), (Fraction(0, 1), Fraction(0, 1))], 2)])') == '((Fraction(1, 1), Fraction(0, 1)), [([(Fraction(1, 1), Fraction(0, 1)), (Fraction(0, 1), Fraction(0, 1))], 2)])'

def test_call_4():
    assert _run('gaussian_rational_factor_list([], 0)  # ((Fraction(0, 1), Fraction(0, 1)), [])') == '((Fraction(0, 1), Fraction(0, 1)), [])'

def test_call_5():
    assert _run("clear_gaussian_denominators([('1/2', '1/3'), '3/4'], 0)  # (12, [(6, 4), (9, 0)])") == '(12, [(6, 4), (9, 0)])'

def test_call_6():
    assert _run('clear_gaussian_denominators([1, (0, 1)], 0)  # (1, [(1, 0), (0, 1)])') == '(1, [(1, 0), (0, 1)])'

def test_call_7():
    assert _run("clear_gaussian_denominators([['1/2'], [(0, '1/3'), 1]], 1)  # (6, [[(3, 0)], [(0, 2), (6, 0)]])") == '(6, [[(3, 0)], [(0, 2), (6, 0)]])'

def test_call_8():
    assert _run('clear_gaussian_denominators([[]], 1)  # (1, [[]])') == '(1, [[]])'

def test_call_9():
    assert _run("clear_gaussian_denominators(['-1/2', ('-3/4', 0)], 0)  # (4, [(-2, 0), (-3, 0)])") == '(4, [(-2, 0), (-3, 0)])'

def test_call_10():
    assert _run('integral_factor_scales([2, (1, 1)], 0)  # [((Fraction(1, 1), Fraction(-1, 1)), 1)]') == '[((Fraction(1, 1), Fraction(-1, 1)), 1)]'

def test_call_11():
    assert _run('integral_factor_scales([4, 4, 1], 0)  # [((Fraction(2, 1), Fraction(0, 1)), 2)]') == '[((Fraction(2, 1), Fraction(0, 1)), 2)]'

def test_call_12():
    assert _run('integral_factor_scales([1, 0, 1], 0)  # [((Fraction(1, 1), Fraction(0, 1)), 1), ((Fraction(1, 1), Fraction(0, 1)), 1)]') == '[((Fraction(1, 1), Fraction(0, 1)), 1), ((Fraction(1, 1), Fraction(0, 1)), 1)]'

def test_call_13():
    assert _run('integral_factor_scales([], 0)  # []') == '[]'
