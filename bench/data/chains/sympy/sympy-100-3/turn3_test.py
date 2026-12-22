import importlib

_mod = importlib.import_module('sympy.printing.pretty.feedback_product_lowering')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'from unittest import mock\nfrom sympy.core.sympify import sympify\nfrom sympy.matrices.expressions.matexpr import MatrixSymbol\nfrom sympy.matrices.expressions.matmul import MatMul\nfrom sympy.printing import aesaracode\nfrom sympy.printing.aesaracode import AesaraPrinter\nfrom sympy.printing.pretty.feedback_lowering import matpow_dot_chain\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run("matmul_dot_chain(['A', 'B', 'C']) == ('dot', ('dot', 'A', 'B'), 'C')") == 'True'

def test_call_1():
    assert _run("matmul_dot_chain(['A']) == 'A'") == 'True'

def test_call_2():
    assert _run("matmul_dot_chain(['A', 'B'], 3) == ('dot', ('dot', 3, 'A'), 'B')") == 'True'

def test_call_3():
    assert _run("matmul_dot_chain(['A', 'A'], -1) == ('dot', ('dot', -1, 'A'), 'A')") == 'True'

def test_call_4():
    assert _run("cached_tensor_leaves(['A', 'B', 'A']) == [('A', 'floatX', (None, None)), ('B', 'floatX', (None, None))]") == 'True'

def test_call_5():
    assert _run("cached_tensor_leaves(['K', 'G'], {'G': 'float32'}) == [('K', 'floatX', (None, None)), ('G', 'float32', (None, None))]") == 'True'

def test_call_6():
    assert _run("cached_tensor_leaves(['A'], {'A': 'int64'}, 3) == [('A', 'int64', (None, None))]") == 'True'

def test_call_7():
    assert _run("lowered_dot_count(['G', 'H'], 3) == 4") == 'True'

def test_call_8():
    assert _run("lowered_dot_count(['G'], 2) == 2") == 'True'

def test_call_9():
    assert _run("lowered_dot_count(['G', 'H', 'K'], 1) == 3") == 'True'

def test_call_10():
    assert _run("lowered_dot_count(['G', 'H', 'K'], 0) is None") == 'True'

def test_call_11():
    assert _run("lowered_dot_count(['G', 'H'], -1) is None") == 'True'
