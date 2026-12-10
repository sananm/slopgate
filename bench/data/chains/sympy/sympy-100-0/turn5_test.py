import importlib

_mod = importlib.import_module('sympy.polys.sqfaudit')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'from fractions import Fraction\nfrom sympy.polys.domains import ZZ, QQ\nfrom sympy.polys.densebasic import dup_degree\nfrom sympy.polys.densearith import dup_mul, dup_exquo_ground\nfrom sympy.polys.sqfreetools import dup_sqf_list_include, dup_sqf_p\nfrom sympy.polys.sqfcontent import folded_content\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run('sqf_factor_shape([2, 10, 16, 8], ZZ)  # -> [(1, 1), (2, 1)]') == '[(1, 1), (2, 1)]'

def test_call_1():
    assert _run('sqf_factor_shape([2, 16, 50, 76, 56, 16], ZZ)  # -> [(1, 0), (2, 1), (3, 1)]') == '[(1, 0), (2, 1), (3, 1)]'

def test_call_2():
    assert _run('sqf_factor_shape([], ZZ)  # -> [(1, -1)]') == '[(1, -1)]'

def test_call_3():
    assert _run('sqf_factor_shape([1, 0, 0, 0], ZZ)  # -> [(1, 0), (3, 1)]') == '[(1, 0), (3, 1)]'

def test_call_4():
    assert _run('sqf_factor_shape([3, -6, 3], QQ)  # -> [(1, 0), (2, 1)]') == '[(1, 0), (2, 1)]'

def test_call_5():
    assert _run('sqf_layer_degrees([2, 16, 50, 76, 56, 16], ZZ)  # -> [2, 2, 1]') == '[2, 2, 1]'

def test_call_6():
    assert _run('sqf_layer_degrees([-1, 2, -1, 0], ZZ)  # -> [2, 1]') == '[2, 1]'

def test_call_7():
    assert _run('sqf_layer_degrees([1, 0, 0, 0], ZZ)  # -> [1, 1, 1]') == '[1, 1, 1]'

def test_call_8():
    assert _run('sqf_layer_degrees([], ZZ)  # -> []') == '[]'

def test_call_9():
    assert _run('sqf_layer_degrees([-3], ZZ)  # -> []') == '[]'

def test_call_10():
    assert _run('unfolded_head([2, 10, 16, 8], ZZ)  # -> (2, [1, 1])') == '(2, [1, 1])'

def test_call_11():
    assert _run('unfolded_head([-1, 2, -1, 0], ZZ)  # -> (-1, [1, 0])') == '(-1, [1, 0])'

def test_call_12():
    assert _run('unfolded_head([QQ(1, 2), 0, QQ(-1, 2)], QQ)  # -> (Fraction(1, 2), [Fraction(1, 1), Fraction(0, 1), Fraction(-1, 1)])') == '(Fraction(1, 2), [Fraction(1, 1), Fraction(0, 1), Fraction(-1, 1)])'

def test_call_13():
    assert _run('unfolded_head([], ZZ)  # -> (0, [])') == '(0, [])'
