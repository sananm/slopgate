import importlib

_mod = importlib.import_module('sympy.polys.gaussian_factor_multiplicity')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'from fractions import Fraction\nfrom sympy.polys.domains import QQ, QQ_I\nfrom sympy.polys.densebasic import dmp_degree_list\nfrom sympy.polys.densearith import dup_mul\nfrom sympy.polys.factortools import dup_factor_list_include\nfrom sympy.polys.gaussian_factor_consistency import dispatched_factor_list\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run('multiplicity_groups([]) == [(1, [])]') == 'True'

def test_call_1():
    assert _run('multiplicity_groups([7]) == [(1, [(Fraction(7, 1), Fraction(0, 1))])]') == 'True'

def test_call_2():
    assert _run('multiplicity_groups([2, 0, 4, 0]) == [(1, [(Fraction(2, 1), Fraction(0, 1)), (Fraction(0, 1), Fraction(0, 1)), (Fraction(4, 1), Fraction(0, 1)), (Fraction(0, 1), Fraction(0, 1))])]') == 'True'

def test_call_3():
    assert _run('multiplicity_groups([3, 0, 12, 0, 12, 0]) == [(1, [(Fraction(3, 1), Fraction(0, 1)), (Fraction(0, 1), Fraction(0, 1))]), (2, [(Fraction(1, 1), Fraction(0, 1)), (Fraction(0, 1), Fraction(0, 1)), (Fraction(2, 1), Fraction(0, 1))])]') == 'True'

def test_call_4():
    assert _run('multiplicity_groups([(1, 1), (2, 2)]) == [(1, [(Fraction(1, 1), Fraction(1, 1)), (Fraction(2, 1), Fraction(2, 1))])]') == 'True'

def test_call_5():
    assert _run('root_multiplicity([1, 0, 1], (0, 1)) == 1') == 'True'

def test_call_6():
    assert _run('root_multiplicity([1, 0, 0, 0], 0) == 3') == 'True'

def test_call_7():
    assert _run("root_multiplicity([4, -4, 1], '1/2') == 2") == 'True'

def test_call_8():
    assert _run('root_multiplicity([1, 0, 2], (0, 1)) == 0') == 'True'

def test_call_9():
    assert _run('root_multiplicity([], 5) is None') == 'True'

def test_call_10():
    assert _run('factor_degree_signature([[1, 0], []], 1) == [((0, 1), 1), ((1, 0), 1)]') == 'True'

def test_call_11():
    assert _run('factor_degree_signature([[1, 0], [], []], 1) == [((0, 1), 1), ((1, 0), 2)]') == 'True'

def test_call_12():
    assert _run('factor_degree_signature([[1], [], [1, 0, 0]], 1) == [((1, 1), 1), ((1, 1), 1)]') == 'True'

def test_call_13():
    assert _run('factor_degree_signature([[]], 1) == []') == 'True'
