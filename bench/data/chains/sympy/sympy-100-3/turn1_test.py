import importlib

_mod = importlib.import_module('sympy.printing.pretty.feedback_layout')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'from sympy.physics.control import TransferFunction, Series, Feedback, MIMOSeries, MIMOFeedback, TransferFunctionMatrix\nfrom sympy.printing.pretty.pretty import PrettyPrinter\nfrom sympy.printing.pretty.stringpict import stringPict\nfrom sympy.abc import s\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run("loop_gain_factors(Feedback(TransferFunction(1, s, s), TransferFunction(1, 1, s)))  # ['TransferFunction(1, s, s)']") == "['TransferFunction(1, s, s)']"

def test_call_1():
    assert _run("loop_gain_factors(Feedback(TransferFunction(1, s, s), TransferFunction(2, s + 3, s)))  # ['TransferFunction(1, s, s)', 'TransferFunction(2, s + 3, s)']") == "['TransferFunction(1, s, s)', 'TransferFunction(2, s + 3, s)']"

def test_call_2():
    assert _run("loop_gain_factors(Feedback(TransferFunction(1, 1, s), TransferFunction(5, s, s)))  # ['TransferFunction(5, s, s)']") == "['TransferFunction(5, s, s)']"

def test_call_3():
    assert _run("loop_gain_factors(Feedback(TransferFunction(2, 2, s), TransferFunction(5, s, s)))  # ['TransferFunction(2, 2, s)', 'TransferFunction(5, s, s)']") == "['TransferFunction(2, 2, s)', 'TransferFunction(5, s, s)']"

def test_call_4():
    assert _run("loop_gain_factors(Feedback(Series(TransferFunction(1, s, s), TransferFunction(3, s + 1, s)), TransferFunction(1, 1, s)))  # ['TransferFunction(1, s, s)', 'TransferFunction(3, s + 1, s)']") == "['TransferFunction(1, s, s)', 'TransferFunction(3, s + 1, s)']"

def test_call_5():
    assert _run("loop_gain_factors(Feedback(TransferFunction(1, s, s), Series(TransferFunction(1, 1, s), TransferFunction(4, s, s))))  # ['TransferFunction(1, s, s)', 'TransferFunction(1, 1, s)', 'TransferFunction(4, s, s)']") == "['TransferFunction(1, s, s)', 'TransferFunction(1, 1, s)', 'TransferFunction(4, s, s)']"

def test_call_6():
    assert _run("denominator_operator(Feedback(TransferFunction(1, s, s), TransferFunction(2, s + 3, s)))  # ' + '") == "' + '"

def test_call_7():
    assert _run("denominator_operator(Feedback(TransferFunction(1, s, s), TransferFunction(2, s + 3, s), sign=1))  # ' - '") == "' - '"

def test_call_8():
    assert _run("denominator_operator(MIMOFeedback(TransferFunctionMatrix([[TransferFunction(1, s, s)]]), TransferFunctionMatrix([[TransferFunction(2, 1, s)]])))  # 'I + '") == "'I + '"

def test_call_9():
    assert _run("denominator_operator(MIMOFeedback(TransferFunctionMatrix([[TransferFunction(1, s, s)]]), TransferFunctionMatrix([[TransferFunction(2, 1, s)]]), sign=1))  # 'I - '") == "'I - '"

def test_call_10():
    assert _run("mimo_drawing_order(MIMOFeedback(TransferFunctionMatrix([[TransferFunction(1, s, s)]]), TransferFunctionMatrix([[TransferFunction(2, 1, s)]])))  # ['TransferFunction(1, s, s)', 'TransferFunction(2, 1, s)', 'TransferFunction(1, s, s)']") == "['TransferFunction(1, s, s)', 'TransferFunction(2, 1, s)', 'TransferFunction(1, s, s)']"

def test_call_11():
    assert _run("mimo_drawing_order(MIMOFeedback(MIMOSeries(TransferFunctionMatrix([[TransferFunction(3, s, s)]]), TransferFunctionMatrix([[TransferFunction(1, s + 1, s)]])), TransferFunctionMatrix([[TransferFunction(2, 1, s)]])))  # ['TransferFunction(1, s + 1, s)', 'TransferFunction(3, s, s)', 'TransferFunction(2, 1, s)', 'TransferFunction(1, s + 1, s)', 'TransferFunction(3, s, s)']") == "['TransferFunction(1, s + 1, s)', 'TransferFunction(3, s, s)', 'TransferFunction(2, 1, s)', 'TransferFunction(1, s + 1, s)', 'TransferFunction(3, s, s)']"
