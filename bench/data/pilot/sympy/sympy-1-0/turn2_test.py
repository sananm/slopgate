import importlib

_mod = importlib.import_module('sympy.polys.puiseux_reciprocals')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'from sympy import Rational\nfrom sympy.polys.domains import QQ\nfrom sympy.polys.puiseux import puiseux_ring\nfrom sympy.polys.ring_series import rs_puiseux, rs_series_inversion\nfrom sympy.polys.puiseux_expansions import cos_sin_terms\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run("reciprocal_terms({'0': 1, '1': 1}, 4) == [('0', '1'), ('1', '-1'), ('2', '1'), ('3', '-1')]") == 'True'

def test_call_1():
    assert _run("reciprocal_terms({'0': 1, '1/2': 1}, 2) == [('0', '1'), ('1/2', '-1'), ('1', '1'), ('3/2', '-1')]") == 'True'

def test_call_2():
    assert _run("reciprocal_terms({'1/2': 1, '1': 1}, 2) == [('-1/2', '1'), ('0', '-1'), ('1/2', '1'), ('1', '-1'), ('3/2', '1')]") == 'True'

def test_call_3():
    assert _run("reciprocal_terms({'0': 2, '1': 1}, 3) == [('0', '1/2'), ('1', '-1/4'), ('2', '1/8')]") == 'True'

def test_call_4():
    assert _run("sec_terms({'1': 1}, 6) == [('0', '1'), ('2', '1/2'), ('4', '5/24')]") == 'True'

def test_call_5():
    assert _run("sec_terms({'1/2': 1}, 3) == [('0', '1'), ('1', '1/2'), ('2', '5/24')]") == 'True'

def test_call_6():
    assert _run("sec_terms({'1': 2}, 4) == [('0', '1'), ('2', '2')]") == 'True'

def test_call_7():
    assert _run("sec_terms({}, 4) == [('0', '1')]") == 'True'

def test_call_8():
    assert _run("tan_terms({'1': 1}, 6) == [('1', '1'), ('3', '1/3'), ('5', '2/15')]") == 'True'

def test_call_9():
    assert _run("tan_terms({'1/3': 1}, 2) == [('1/3', '1'), ('1', '1/3'), ('5/3', '2/15')]") == 'True'

def test_call_10():
    assert _run("tan_terms({'1': 1, '2': 1}, 4) == [('1', '1'), ('2', '1'), ('3', '1/3')]") == 'True'

def test_call_11():
    assert _run("tan_terms({'1': -1}, 4) == [('1', '-1'), ('3', '-1/3')]") == 'True'

def test_call_12():
    assert _run('tan_terms({}, 5) == []') == 'True'
