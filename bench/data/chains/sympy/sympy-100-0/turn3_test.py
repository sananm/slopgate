import importlib

_mod = importlib.import_module('sympy.polys.sqfsignature')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'from fractions import Fraction\nfrom sympy.polys.domains import ZZ, QQ\nfrom sympy.polys.densebasic import dup_degree\nfrom sympy.polys.densetools import dup_diff\nfrom sympy.polys.euclidtools import dup_gcd\nfrom sympy.polys.sqfreetools import dup_sqf_list, dup_sqf_part\nfrom sympy.polys.sturmprofile import sturm_variation_profile\nfrom sympy.polys.rootmultiplicity import real_multiplicity_layers\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run('sqf_real_root_table([1, -1, -1, 1], ZZ) == [(1, 1, 1), (2, 1, 1)]') == 'True'

def test_call_1():
    assert _run('sqf_real_root_table([-2, 2, 2, -2], ZZ) == [(1, 1, 1), (2, 1, 1)]') == 'True'

def test_call_2():
    assert _run('sqf_real_root_table([1, -3, 2, -6, 1, -3], ZZ) == [(1, 1, 1), (2, 2, 0)]') == 'True'

def test_call_3():
    assert _run('sqf_real_root_table([1, -3, 3, -1], QQ) == [(3, 1, 1)]') == 'True'

def test_call_4():
    assert _run('sqf_real_root_table([7], ZZ) == []') == 'True'

def test_call_5():
    assert _run('sqf_real_root_table([], QQ) == []') == 'True'

def test_call_6():
    assert _run('sqf_signature([-2, 2, 2, -2], ZZ) == (-2, [1, 1])') == 'True'

def test_call_7():
    assert _run('sqf_signature([1, -3, 3, -1], ZZ) == (1, [0, 0, 1])') == 'True'

def test_call_8():
    assert _run('sqf_signature([QQ(1, 2), QQ(-1, 2)], QQ) == (Fraction(1, 2), [1])') == 'True'

def test_call_9():
    assert _run('sqf_signature([-6], ZZ) == (-6, [])') == 'True'

def test_call_10():
    assert _run('sqf_signature([], QQ) == (Fraction(0, 1), [])') == 'True'

def test_call_11():
    assert _run('derivative_shared_root_counts([1, -1, -1, 1], [-1, 0, 1, 2, 3, 4], ZZ) == [2, 2, 1, 0, 0, 2]') == 'True'

def test_call_12():
    assert _run('derivative_shared_root_counts([1, 0, -1, 0], [1, 2, 3, 5], QQ) == [0, 1, 0, 3]') == 'True'

def test_call_13():
    assert _run('derivative_shared_root_counts([], [0, 2], ZZ) == [0, 0]') == 'True'
