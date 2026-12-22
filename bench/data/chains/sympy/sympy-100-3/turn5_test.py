import importlib

_mod = importlib.import_module('sympy.printing.pretty.feedback_signal_cache')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'from unittest import mock\nfrom sympy.core.function import Function\nfrom sympy.core.symbol import Symbol\nfrom sympy.core.sympify import sympify\nfrom sympy.matrices.expressions.matexpr import MatrixSymbol\nfrom sympy.printing import aesaracode\nfrom sympy.printing.aesaracode import AesaraPrinter\nfrom sympy.printing.pretty.feedback_leaf_cache import shared_leaf_growth\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run("signal_cache_entries([('r', ['t']), ('e', ['t'])])  # [('r_t', ('t',), 'floatX', ()), ('e_t', ('t',), 'floatX', ())]") == "[('r_t', ('t',), 'floatX', ()), ('e_t', ('t',), 'floatX', ())]"

def test_call_1():
    assert _run("signal_cache_entries([('r', ['t']), ('r', ['t'])])  # [('r_t', ('t',), 'floatX', ())]") == "[('r_t', ('t',), 'floatX', ())]"

def test_call_2():
    assert _run("signal_cache_entries([('y', ['t']), ('y', ['t', 'k'])])  # [('y_t', ('t',), 'floatX', ()), ('y_t', ('t', 'k'), 'floatX', ())]") == "[('y_t', ('t',), 'floatX', ()), ('y_t', ('t', 'k'), 'floatX', ())]"

def test_call_3():
    assert _run("signal_cache_entries([('u', ['t - 1'])], dtypes={'u': 'float64'}, broadcastables={'u': (False,)})  # [('u_t - 1', ('t - 1',), 'float64', (False,))]") == "[('u_t - 1', ('t - 1',), 'float64', (False,))]"

def test_call_4():
    assert _run("signal_cache_entries([('u', ['t']), ('v', ['t'])], dtypes={'v': 'int32'})  # [('u_t', ('t',), 'floatX', ()), ('v_t', ('t',), 'int32', ())]") == "[('u_t', ('t',), 'floatX', ()), ('v_t', ('t',), 'int32', ())]"

def test_call_5():
    assert _run('signal_cache_entries([])  # []') == '[]'

def test_call_6():
    assert _run("predicted_leaf_growth([(['G', 'H'], 2), (['G', 'K'], 2)])  # [2, 1]") == '[2, 1]'

def test_call_7():
    assert _run("predicted_leaf_growth([(['G', 'G', 'H'], 2), (['G'], 3)])  # [2, 1]") == '[2, 1]'

def test_call_8():
    assert _run('predicted_leaf_growth([])  # []') == '[]'

def test_call_9():
    assert _run("shared_variable_names([('A', 2), ('A', 3)], [('f', ['t']), ('f', ['t', 'u'])], ['f_t'])  # [('A', 2), ('f_t', 3)]") == "[('A', 2), ('f_t', 3)]"

def test_call_10():
    assert _run("shared_variable_names([('A', 2), ('A', 2)], [], ['A'])  # [('A', 2)]") == "[('A', 2)]"

def test_call_11():
    assert _run("shared_variable_names([('G', 2)], [('G', ['t'])], [])  # []") == '[]'

def test_call_12():
    assert _run("shared_variable_names([], [('e', ['t'])], ['e_t', 'e_t'])  # [('e_t', 2)]") == "[('e_t', 2)]"
