import importlib

_mod = importlib.import_module('sympy.printing.pretty.feedback_lowering')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'from unittest import mock\nfrom sympy.core.numbers import Rational\nfrom sympy.matrices.expressions.matexpr import MatrixSymbol\nfrom sympy.matrices.expressions.matpow import MatPow\nfrom sympy.physics.control import TransferFunction, TransferFunctionMatrix, Feedback, MIMOFeedback\nfrom sympy.printing import aesaracode\nfrom sympy.printing.aesaracode import AesaraPrinter\nfrom sympy.printing.pretty.feedback_layout import denominator_operator, mimo_drawing_order\nfrom sympy.abc import s\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run("matpow_dot_chain('G', 3)  # ('dot', ('dot', ('dot', 1, 'G'), 'G'), 'G')") == "('dot', ('dot', ('dot', 1, 'G'), 'G'), 'G')"

def test_call_1():
    assert _run("matpow_dot_chain('G', 1)  # ('dot', 1, 'G')") == "('dot', 1, 'G')"

def test_call_2():
    assert _run("matpow_dot_chain('G', 0)  # None") == 'None'

def test_call_3():
    assert _run("matpow_dot_chain('G', -2)  # None") == 'None'

def test_call_4():
    assert _run("matpow_dot_chain('G', 2.0)  # None") == 'None'

def test_call_5():
    assert _run("neumann_lowering(MIMOFeedback(TransferFunctionMatrix([[TransferFunction(1, s + 1, s)]]), TransferFunctionMatrix([[TransferFunction(2, s, s)]])), 3)  # [('+', 0, None), ('-', 1, 1), ('+', 2, 2), ('-', 3, 3)]") == "[('+', 0, None), ('-', 1, 1), ('+', 2, 2), ('-', 3, 3)]"

def test_call_6():
    assert _run("neumann_lowering(MIMOFeedback(TransferFunctionMatrix([[TransferFunction(1, s + 1, s)]]), TransferFunctionMatrix([[TransferFunction(2, s, s)]]), sign=1), 2)  # [('+', 0, None), ('+', 1, 1), ('+', 2, 2)]") == "[('+', 0, None), ('+', 1, 1), ('+', 2, 2)]"

def test_call_7():
    assert _run("neumann_lowering(Feedback(TransferFunction(1, s + 1, s), TransferFunction(2, s, s)), 1)  # [('+', 0, None), ('-', 1, 1)]") == "[('+', 0, None), ('-', 1, 1)]"

def test_call_8():
    assert _run("neumann_lowering(Feedback(TransferFunction(1, s + 1, s), TransferFunction(2, s, s)), 0)  # [('+', 0, None)]") == "[('+', 0, None)]"

def test_call_9():
    assert _run("loop_power_blocks(MIMOFeedback(TransferFunctionMatrix([[TransferFunction(1, s + 1, s)]]), TransferFunctionMatrix([[TransferFunction(2, s, s)]])), 2)  # ['1', 'TransferFunction(1, s + 1, s)', 'TransferFunction(2, s, s)', 'TransferFunction(1, s + 1, s)', 'TransferFunction(2, s, s)']") == "['1', 'TransferFunction(1, s + 1, s)', 'TransferFunction(2, s, s)', 'TransferFunction(1, s + 1, s)', 'TransferFunction(2, s, s)']"

def test_call_10():
    assert _run("loop_power_blocks(MIMOFeedback(TransferFunctionMatrix([[TransferFunction(1, s + 1, s)]]), TransferFunctionMatrix([[TransferFunction(2, s, s)]])), 1)  # ['1', 'TransferFunction(1, s + 1, s)', 'TransferFunction(2, s, s)']") == "['1', 'TransferFunction(1, s + 1, s)', 'TransferFunction(2, s, s)']"

def test_call_11():
    assert _run('loop_power_blocks(MIMOFeedback(TransferFunctionMatrix([[TransferFunction(1, s + 1, s)]]), TransferFunctionMatrix([[TransferFunction(2, s, s)]])), 0)  # []') == '[]'
