import importlib

_mod = importlib.import_module('sympy.polys.puiseux_area_functions')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'from sympy import Rational\nfrom sympy.polys.domains import QQ\nfrom sympy.polys.puiseux import puiseux_ring\nfrom sympy.polys.ring_series import rs_asinh\nfrom sympy.polys.puiseux_hyperbolic_inverses import atanh_terms\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run("asinh_terms({'1/2': 1}, 2)  # -> [('1/2', '1'), ('3/2', '-1/6')]") == "[('1/2', '1'), ('3/2', '-1/6')]"

def test_call_1():
    assert _run("asinh_terms({'1': 1}, 6)  # -> [('1', '1'), ('3', '-1/6'), ('5', '3/40')]") == "[('1', '1'), ('3', '-1/6'), ('5', '3/40')]"

def test_call_2():
    assert _run("asinh_terms({'1/3': 2}, 1)  # -> [('1/3', '2')]") == "[('1/3', '2')]"

def test_call_3():
    assert _run("asinh_terms({'1/2': 1, '1': 1}, 2)  # -> [('1/2', '1'), ('1', '1'), ('3/2', '-1/6')]") == "[('1/2', '1'), ('1', '1'), ('3/2', '-1/6')]"

def test_call_4():
    assert _run("asinh_terms({'1/2': 1, '2': 0}, 2)  # -> [('1/2', '1'), ('3/2', '-1/6')]") == "[('1/2', '1'), ('3/2', '-1/6')]"

def test_call_5():
    assert _run('asinh_terms({}, 5)  # -> []') == '[]'

def test_call_6():
    assert _run("hyperbolic_inverse_gap({'1/2': 1}, 2)  # -> [('3/2', '1/2')]") == "[('3/2', '1/2')]"

def test_call_7():
    assert _run("hyperbolic_inverse_gap({'1': 1}, 6)  # -> [('3', '1/2'), ('5', '1/8')]") == "[('3', '1/2'), ('5', '1/8')]"

def test_call_8():
    assert _run("hyperbolic_inverse_gap({'1/3': 2}, 1)  # -> []") == '[]'

def test_call_9():
    assert _run("leading_agreement({'1/2': 1, '1': 1}, 2)  # -> (2, '3/2')") == "(2, '3/2')"

def test_call_10():
    assert _run("leading_agreement({'1/2': 1}, 2)  # -> (1, '3/2')") == "(1, '3/2')"

def test_call_11():
    assert _run("leading_agreement({'1/3': 2}, 1)  # -> (1, None)") == '(1, None)'

def test_call_12():
    assert _run('leading_agreement({}, 3)  # -> (0, None)') == '(0, None)'
