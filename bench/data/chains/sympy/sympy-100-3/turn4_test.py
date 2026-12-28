import importlib

_mod = importlib.import_module('sympy.printing.pretty.feedback_leaf_cache')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'from unittest import mock\nfrom sympy.core.sympify import sympify\nfrom sympy.matrices.expressions.matexpr import MatrixSymbol\nfrom sympy.matrices.expressions.matmul import MatMul\nfrom sympy.printing import aesaracode\nfrom sympy.printing.aesaracode import AesaraPrinter\nfrom sympy.printing.pretty.feedback_product_lowering import matmul_dot_chain\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run("gain_cache_entries(['A', 'B']) == [('A', 'MatrixSymbol', 'floatX', (None, None)), ('B', 'MatrixSymbol', 'floatX', (None, None))]") == 'True'

def test_call_1():
    assert _run("gain_cache_entries(['G', 'H', 'G'], 'k') == [('k', 'Symbol', 'floatX', ()), ('G', 'MatrixSymbol', 'floatX', (None, None)), ('H', 'MatrixSymbol', 'floatX', (None, None))]") == 'True'

def test_call_2():
    assert _run("gain_cache_entries(['P'], 3) == [('P', 'MatrixSymbol', 'floatX', (None, None))]") == 'True'

def test_call_3():
    assert _run("gain_cache_entries(['A', 'A'], 1, 3) == [('A', 'MatrixSymbol', 'floatX', (None, None))]") == 'True'

def test_call_4():
    assert _run("gain_cache_entries(['A'], 'k', 4) == [('k', 'Symbol', 'floatX', ()), ('A', 'MatrixSymbol', 'floatX', (None, None))]") == 'True'

def test_call_5():
    assert _run("shared_leaf_growth([(['G', 'H'], 2), (['H', 'G'], 2)]) == [2, 0]") == 'True'

def test_call_6():
    assert _run("shared_leaf_growth([(['G'], 2), (['G'], 3), (['G'], 2)]) == [1, 1, 0]") == 'True'

def test_call_7():
    assert _run("shared_leaf_growth([(['A', 'A', 'A'], 2)]) == [1]") == 'True'

def test_call_8():
    assert _run('shared_leaf_growth([]) == []') == 'True'

def test_call_9():
    assert _run("typed_dot_chain(['A', 'B'], 'k', {'k': 'int64', 'B': 'float32'}) == ('dot', ('dot', ('k', 'int64', ()), ('A', 'floatX', (None, None))), ('B', 'float32', (None, None)))") == 'True'

def test_call_10():
    assert _run("typed_dot_chain(['A']) == ('A', 'floatX', (None, None))") == 'True'

def test_call_11():
    assert _run("typed_dot_chain(['A', 'A'], 1, {'A': 'float64'}) == ('dot', ('A', 'float64', (None, None)), ('A', 'float64', (None, None)))") == 'True'
