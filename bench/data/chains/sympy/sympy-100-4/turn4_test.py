import importlib

_mod = importlib.import_module('sympy.polys.gaussian_factor_consistency')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'from fractions import Fraction\nfrom sympy.polys.domains import QQ, QQ_I\nfrom sympy.polys.densebasic import dmp_ground, dmp_one, dmp_strip\nfrom sympy.polys.densearith import dmp_mul, dmp_pow, dmp_mul_ground\nfrom sympy.polys.factortools import dmp_factor_list, dmp_factor_list_include\nfrom sympy.polys.gaussian_rational_factor import gaussian_rational_factor_list\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run('dispatched_factor_list([1, 0, 1], 0)  # -> ((Fraction(1, 1), Fraction(0, 1)), [([(Fraction(1, 1), Fraction(0, 1)), (Fraction(0, 1), Fraction(-1, 1))], 1), ([(Fraction(1, 1), Fraction(0, 1)), (Fraction(0, 1), Fraction(1, 1))], 1)])') == '((Fraction(1, 1), Fraction(0, 1)), [([(Fraction(1, 1), Fraction(0, 1)), (Fraction(0, 1), Fraction(-1, 1))], 1), ([(Fraction(1, 1), Fraction(0, 1)), (Fraction(0, 1), Fraction(1, 1))], 1)])'

def test_call_1():
    assert _run('dispatched_factor_list([2, 0, 2], 0)  # -> ((Fraction(2, 1), Fraction(0, 1)), [([(Fraction(1, 1), Fraction(0, 1)), (Fraction(0, 1), Fraction(-1, 1))], 1), ([(Fraction(1, 1), Fraction(0, 1)), (Fraction(0, 1), Fraction(1, 1))], 1)])') == '((Fraction(2, 1), Fraction(0, 1)), [([(Fraction(1, 1), Fraction(0, 1)), (Fraction(0, 1), Fraction(-1, 1))], 1), ([(Fraction(1, 1), Fraction(0, 1)), (Fraction(0, 1), Fraction(1, 1))], 1)])'

def test_call_2():
    assert _run('dispatched_factor_list([1, 0, 0, 0], 0)  # -> ((Fraction(1, 1), Fraction(0, 1)), [([(Fraction(1, 1), Fraction(0, 1)), (Fraction(0, 1), Fraction(0, 1))], 3)])') == '((Fraction(1, 1), Fraction(0, 1)), [([(Fraction(1, 1), Fraction(0, 1)), (Fraction(0, 1), Fraction(0, 1))], 3)])'

def test_call_3():
    assert _run('dispatched_factor_list([[1, 0], []], 1)  # -> ((Fraction(1, 1), Fraction(0, 1)), [([[(Fraction(1, 1), Fraction(0, 1)), (Fraction(0, 1), Fraction(0, 1))]], 1), ([[(Fraction(1, 1), Fraction(0, 1))], []], 1)])') == '((Fraction(1, 1), Fraction(0, 1)), [([[(Fraction(1, 1), Fraction(0, 1)), (Fraction(0, 1), Fraction(0, 1))]], 1), ([[(Fraction(1, 1), Fraction(0, 1))], []], 1)])'

def test_call_4():
    assert _run('dispatched_factor_list([[]], 1)  # -> ((Fraction(0, 1), Fraction(0, 1)), [])') == '((Fraction(0, 1), Fraction(0, 1)), [])'

def test_call_5():
    assert _run('folded_factor_list([2, 0, 2], 0)  # -> [([(Fraction(2, 1), Fraction(0, 1)), (Fraction(0, 1), Fraction(-2, 1))], 1), ([(Fraction(1, 1), Fraction(0, 1)), (Fraction(0, 1), Fraction(1, 1))], 1)]') == '[([(Fraction(2, 1), Fraction(0, 1)), (Fraction(0, 1), Fraction(-2, 1))], 1), ([(Fraction(1, 1), Fraction(0, 1)), (Fraction(0, 1), Fraction(1, 1))], 1)]'

def test_call_6():
    assert _run('folded_factor_list([3], 0)  # -> [([(Fraction(3, 1), Fraction(0, 1))], 1)]') == '[([(Fraction(3, 1), Fraction(0, 1))], 1)]'

def test_call_7():
    assert _run('folded_factor_list([[]], 1)  # -> [([[]], 1)]') == '[([[]], 1)]'

def test_call_8():
    assert _run('folded_factor_list([(0, 1), 0, 0], 0)  # -> [([(Fraction(0, 1), Fraction(1, 1)), (Fraction(0, 1), Fraction(0, 1))], 2)]') == '[([(Fraction(0, 1), Fraction(1, 1)), (Fraction(0, 1), Fraction(0, 1))], 2)]'

def test_call_9():
    assert _run('factorizations_agree([2, 0, 2], 0)  # -> (True, True)') == '(True, True)'

def test_call_10():
    assert _run('factorizations_agree([(0, 1), 0, 0], 0)  # -> (True, False)') == '(True, False)'

def test_call_11():
    assert _run('factorizations_agree([[]], 1)  # -> (True, True)') == '(True, True)'

def test_call_12():
    assert _run("factorizations_agree(['1/2', 0, '-1/2'], 0)  # -> (True, True)") == '(True, True)'

def test_call_13():
    assert _run('factorizations_agree([[1, 0], []], 1)  # -> (True, True)') == '(True, True)'
