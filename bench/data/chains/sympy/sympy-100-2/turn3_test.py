import importlib

_mod = importlib.import_module('sympy.printing.mathml_rational_audit')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'import math\nimport sympy\nfrom sympy.printing.mathml import MathMLContentPrinter\nfrom sympy.printing.mathml_entry_audit import fraction_grid\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run("denominator_lcm_grid(sympy.Matrix([[sympy.Rational(1, 2), sympy.Rational(-1, 3)], [2, sympy.Symbol('x')]]))  # (6, [[3, -2], [12, None]])") == '(6, [[3, -2], [12, None]])'

def test_call_1():
    assert _run('denominator_lcm_grid(sympy.Matrix([[sympy.Rational(-5, 6), sympy.Rational(7, 4)]]))  # (12, [[-10, 21]])') == '(12, [[-10, 21]])'

def test_call_2():
    assert _run('denominator_lcm_grid(sympy.Matrix([[sympy.I, sympy.Rational(3, 4)]]))  # (4, [[None, 3]])') == '(4, [[None, 3]])'

def test_call_3():
    assert _run('denominator_lcm_grid(sympy.Matrix([[sympy.Float(0.5), 1]]))  # (1, [[None, 1]])') == '(1, [[None, 1]])'

def test_call_4():
    assert _run('denominator_lcm_grid(sympy.zeros(0, 3))  # (1, [])') == '(1, [])'

def test_call_5():
    assert _run('denominator_lcm_grid(sympy.zeros(2, 0))  # (1, [[], []])') == '(1, [[], []])'

def test_call_6():
    assert _run("factored_content_markup(sympy.Matrix([[sympy.Rational(1, 2), sympy.Rational(-1, 3)], [2, 0]]))  # '<apply><times/><apply><divide/><cn>1</cn><cn>6</cn></apply><matrix><matrixrow><cn>3</cn><cn>-2</cn></matrixrow><matrixrow><cn>12</cn><cn>0</cn></matrixrow></matrix></apply>'") == "'<apply><times/><apply><divide/><cn>1</cn><cn>6</cn></apply><matrix><matrixrow><cn>3</cn><cn>-2</cn></matrixrow><matrixrow><cn>12</cn><cn>0</cn></matrixrow></matrix></apply>'"

def test_call_7():
    assert _run("factored_content_markup(sympy.Matrix([[1, 2]]))  # '<matrix><matrixrow><cn>1</cn><cn>2</cn></matrixrow></matrix>'") == "'<matrix><matrixrow><cn>1</cn><cn>2</cn></matrixrow></matrix>'"

def test_call_8():
    assert _run("factored_content_markup(sympy.Matrix([[sympy.Symbol('x'), 1]]))  # None") == 'None'

def test_call_9():
    assert _run("factored_content_markup(sympy.zeros(0, 0))  # '<matrix/>'") == "'<matrix/>'"

def test_call_10():
    assert _run("numeric_tag_drift(sympy.Matrix([[1, sympy.Rational(1, 2)], [sympy.I, sympy.Rational(-3, 4)]]))  # [(0, 1, 'cn', 'apply'), (1, 0, 'imaginaryunit', 'imaginaryi'), (1, 1, 'cn', 'apply')]") == "[(0, 1, 'cn', 'apply'), (1, 0, 'imaginaryunit', 'imaginaryi'), (1, 1, 'cn', 'apply')]"

def test_call_11():
    assert _run("numeric_tag_drift(sympy.Matrix([[sympy.Symbol('x'), sympy.pi, sympy.Float(2.5)]]))  # []") == '[]'

def test_call_12():
    assert _run('numeric_tag_drift(sympy.Matrix([[-sympy.I, 2*sympy.I]]))  # []') == '[]'
