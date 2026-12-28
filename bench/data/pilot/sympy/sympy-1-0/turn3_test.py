import importlib

_mod = importlib.import_module('sympy.polys.puiseux_trig_inverses')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'from sympy import Rational\nfrom sympy.polys.domains import QQ\nfrom sympy.polys.puiseux import puiseux_ring\nfrom sympy.polys.ring_series import rs_atan, rs_cot\nfrom sympy.polys.puiseux_reciprocals import reciprocal_terms\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run("atan_terms({'1': 1}, 6)  # -> [('1', '1'), ('3', '-1/3'), ('5', '1/5')]") == "[('1', '1'), ('3', '-1/3'), ('5', '1/5')]"

def test_call_1():
    assert _run("atan_terms({'1/2': 1}, 2)  # -> [('1/2', '1'), ('3/2', '-1/3')]") == "[('1/2', '1'), ('3/2', '-1/3')]"

def test_call_2():
    assert _run("atan_terms({'1': 1, '2': 1}, 4)  # -> [('1', '1'), ('2', '1'), ('3', '-1/3')]") == "[('1', '1'), ('2', '1'), ('3', '-1/3')]"

def test_call_3():
    assert _run("atan_terms({'1/3': 3, '1': 0}, 1)  # -> [('1/3', '3')]") == "[('1/3', '3')]"

def test_call_4():
    assert _run('atan_terms({}, 5)  # -> []') == '[]'

def test_call_5():
    assert _run("cot_terms({'1': 1}, 4)  # -> [('-1', '1'), ('1', '-1/3'), ('3', '-1/45')]") == "[('-1', '1'), ('1', '-1/3'), ('3', '-1/45')]"

def test_call_6():
    assert _run("cot_terms({'1/2': 1}, 3)  # -> [('-1/2', '1'), ('1/2', '-1/3'), ('3/2', '-1/45'), ('5/2', '-2/945')]") == "[('-1/2', '1'), ('1/2', '-1/3'), ('3/2', '-1/45'), ('5/2', '-2/945')]"

def test_call_7():
    assert _run("cot_terms({'2/4': 1, '1': 0}, 3)  # -> [('-1/2', '1'), ('1/2', '-1/3'), ('3/2', '-1/45'), ('5/2', '-2/945')]") == "[('-1/2', '1'), ('1/2', '-1/3'), ('3/2', '-1/45'), ('5/2', '-2/945')]"

def test_call_8():
    assert _run("cot_terms({'1': 2}, 4)  # -> [('-1', '1/2'), ('1', '-2/3'), ('3', '-8/45')]") == "[('-1', '1/2'), ('1', '-2/3'), ('3', '-8/45')]"

def test_call_9():
    assert _run("cot_terms({'1': 1, '2': 1}, 4)  # -> [('-1', '1'), ('0', '-1'), ('1', '2/3'), ('2', '-4/3'), ('3', '44/45')]") == "[('-1', '1'), ('0', '-1'), ('1', '2/3'), ('2', '-4/3'), ('3', '44/45')]"

def test_call_10():
    assert _run("cot_regular_part({'1': 1}, 4)  # -> [('1', '-1/3'), ('3', '-1/45')]") == "[('1', '-1/3'), ('3', '-1/45')]"

def test_call_11():
    assert _run("cot_regular_part({'1/2': 1}, 3)  # -> [('1/2', '-1/3'), ('3/2', '-1/45'), ('5/2', '-2/945')]") == "[('1/2', '-1/3'), ('3/2', '-1/45'), ('5/2', '-2/945')]"

def test_call_12():
    assert _run("cot_regular_part({'1': 1, '2': 1}, 4)  # -> [('1', '-1/3'), ('2', '-1/3'), ('3', '-1/45')]") == "[('1', '-1/3'), ('2', '-1/3'), ('3', '-1/45')]"

def test_call_13():
    assert _run("cot_regular_part({'1': 2}, 4)  # -> [('1', '-2/3'), ('3', '-8/45')]") == "[('1', '-2/3'), ('3', '-8/45')]"
