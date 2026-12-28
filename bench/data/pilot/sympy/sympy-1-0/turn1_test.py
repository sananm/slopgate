import importlib

_mod = importlib.import_module('sympy.polys.puiseux_expansions')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'from math import gcd\nfrom sympy import Rational\nfrom sympy.polys.domains import QQ\nfrom sympy.polys.puiseux import puiseux_ring\nfrom sympy.polys.ring_series import rs_is_puiseux, rs_exp, rs_cos_sin, pow_xin\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run("ramification_index(['2/5', '2/3', '1'])  # 15") == '15'

def test_call_1():
    assert _run("ramification_index(['1/2'])  # 2") == '2'

def test_call_2():
    assert _run("ramification_index(['3', '1'])  # 1") == '1'

def test_call_3():
    assert _run("ramification_index(['3/4', '1/6'])  # 12") == '12'

def test_call_4():
    assert _run('ramification_index([])  # 1') == '1'

def test_call_5():
    assert _run("exp_terms({'1/2': 1}, 2)  # [('0', '1'), ('1/2', '1'), ('1', '1/2'), ('3/2', '1/6')]") == "[('0', '1'), ('1/2', '1'), ('1', '1/2'), ('3/2', '1/6')]"

def test_call_6():
    assert _run("exp_terms({'1': 1}, 3)  # [('0', '1'), ('1', '1'), ('2', '1/2')]") == "[('0', '1'), ('1', '1'), ('2', '1/2')]"

def test_call_7():
    assert _run("exp_terms({'1': 2}, 3)  # [('0', '1'), ('1', '2'), ('2', '2')]") == "[('0', '1'), ('1', '2'), ('2', '2')]"

def test_call_8():
    assert _run("exp_terms({'2/5': 1, '2/3': 1, '1': 1}, 1)  # [('0', '1'), ('2/5', '1'), ('2/3', '1'), ('4/5', '1/2')]") == "[('0', '1'), ('2/5', '1'), ('2/3', '1'), ('4/5', '1/2')]"

def test_call_9():
    assert _run("exp_terms({}, 5)  # [('0', '1')]") == "[('0', '1')]"

def test_call_10():
    assert _run("cos_sin_terms({'1/3': 1}, 1)  # ([('0', '1'), ('2/3', '-1/2')], [('1/3', '1')])") == "([('0', '1'), ('2/3', '-1/2')], [('1/3', '1')])"

def test_call_11():
    assert _run("cos_sin_terms({'1': 1}, 4)  # ([('0', '1'), ('2', '-1/2')], [('1', '1'), ('3', '-1/6')])") == "([('0', '1'), ('2', '-1/2')], [('1', '1'), ('3', '-1/6')])"

def test_call_12():
    assert _run("cos_sin_terms({}, 3)  # ([('0', '1')], [])") == "([('0', '1')], [])"
