import importlib

_mod = importlib.import_module('sympy.polys.ground_content_normalize')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'from fractions import Fraction\nfrom sympy.polys.domains import ZZ, QQ\nfrom sympy.polys.densebasic import dmp_zero_p\nfrom sympy.polys.densearith import dmp_quo_ground, dmp_mul_ground\nfrom sympy.polys.densetools import dmp_ground_content, dmp_ground_primitive, dmp_ground_extract\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run("split_content([[2, 6], [4, 12]], 1, 'ZZ')  # -> (2, [[1, 3], [2, 6]])") == '(2, [[1, 3], [2, 6]])'

def test_call_1():
    assert _run("split_content([-4, 6, -8], 0, 'ZZ')  # -> (2, [-2, 3, -4])") == '(2, [-2, 3, -4])'

def test_call_2():
    assert _run("split_content([Fraction(1, 2), Fraction(1, 3)], 0, 'QQ')  # -> (Fraction(1, 6), [Fraction(3, 1), Fraction(2, 1)])") == '(Fraction(1, 6), [Fraction(3, 1), Fraction(2, 1)])'

def test_call_3():
    assert _run("split_content([[Fraction(2, 3)], [Fraction(4, 9), Fraction(2, 1)]], 1, 'QQ')  # -> (Fraction(2, 9), [[Fraction(3, 1)], [Fraction(2, 1), Fraction(9, 1)]])") == '(Fraction(2, 9), [[Fraction(3, 1)], [Fraction(2, 1), Fraction(9, 1)]])'

def test_call_4():
    assert _run("split_content([[]], 1, 'ZZ')  # -> (0, [[]])") == '(0, [[]])'

def test_call_5():
    assert _run("common_content([[6, 12], [18]], [[4, 8], [12]], 1, 'ZZ')  # -> (2, [[3, 6], [9]], [[2, 4], [6]])") == '(2, [[3, 6], [9]], [[2, 4], [6]])'

def test_call_6():
    assert _run("common_content([3, 5], [10, 20], 0, 'ZZ')  # -> (1, [3, 5], [10, 20])") == '(1, [3, 5], [10, 20])'

def test_call_7():
    assert _run("common_content([], [-6, 9], 0, 'ZZ')  # -> (3, [], [-2, 3])") == '(3, [], [-2, 3])'

def test_call_8():
    assert _run("common_content([[]], [[]], 1, 'ZZ')  # -> (0, [[]], [[]])") == '(0, [[]], [[]])'

def test_call_9():
    assert _run("common_content([Fraction(1, 2), 1], [Fraction(3, 4)], 0, 'QQ')  # -> (Fraction(1, 4), [Fraction(2, 1), Fraction(4, 1)], [Fraction(3, 1)])") == '(Fraction(1, 4), [Fraction(2, 1), Fraction(4, 1)], [Fraction(3, 1)])'

def test_call_10():
    assert _run("exact_ground_quotient([[2, 0, 3]], 2, 1, 'ZZ')  # -> None") == 'None'

def test_call_11():
    assert _run("exact_ground_quotient([-3, 6], -3, 0, 'ZZ')  # -> [1, -2]") == '[1, -2]'

def test_call_12():
    assert _run("exact_ground_quotient([1, 3], Fraction(1, 2), 0, 'QQ')  # -> [Fraction(2, 1), Fraction(6, 1)]") == '[Fraction(2, 1), Fraction(6, 1)]'

def test_call_13():
    assert _run("exact_ground_quotient([5], 0, 0, 'ZZ')  # -> None") == 'None'
