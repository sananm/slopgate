import importlib

_mod = importlib.import_module('sympy.printing.mathml_assoc_audit')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'import sympy\nfrom sympy.printing.mathml import MathMLContentPrinter\nfrom sympy.printing.mathml_float_audit import float_literal_grid\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run("row_sum_markup(sympy.Matrix([[1.5, -2.5], [0.1, 2]])) == ['<apply><plus/><cn>1.5</cn><cn>-2.5</cn></apply>', '<cn>0.10000000000000001</cn>']") == 'True'

def test_call_1():
    assert _run("row_sum_markup(sympy.Matrix([[1, sympy.Symbol('x')]])) == [None]") == 'True'

def test_call_2():
    assert _run('row_sum_markup(sympy.zeros(0, 3)) == []') == 'True'

def test_call_3():
    assert _run("row_sum_markup(sympy.Matrix([[1e20, 0.0, 2.0]])) == ['<apply><plus/><cn>1.0e+20</cn><cn>0.0</cn><cn>2.0</cn></apply>']") == 'True'

def test_call_4():
    assert _run("row_operand_labels(sympy.Matrix([[1.5, sympy.Symbol('x'), sympy.Rational(1, 2), sympy.pi]])) == [['float:1.5', 'ci', 'apply:divide', 'pi']]") == 'True'

def test_call_5():
    assert _run("row_operand_labels(sympy.Matrix([[-3, 0.25], [2.0, -1.0]])) == [['cn', 'float:0.25'], ['float:2.0', 'float:-1.0']]") == 'True'

def test_call_6():
    assert _run("row_operand_labels(sympy.Matrix([[0.5], [sympy.Symbol('x')]])) == [['float:0.5'], ['ci']]") == 'True'

def test_call_7():
    assert _run('row_operand_labels(sympy.zeros(2, 0)) == [[], []]') == 'True'

def test_call_8():
    assert _run("column_float_products(sympy.Matrix([[1.5, sympy.Symbol('x')], [2.0, 0.1], [-0.5, 3]])) == [(0, 'times', ('1.5', '2.0', '-0.5'))]") == 'True'

def test_call_9():
    assert _run('column_float_products(sympy.Matrix([[1, 2]])) == []') == 'True'

def test_call_10():
    assert _run("column_float_products(sympy.Matrix([[1e20, 0.0], [0.1, 0.0]])) == [(0, 'times', ('1.0e+20', '0.10000000000000001')), (1, 'times', ('0.0', '0.0'))]") == 'True'

def test_call_11():
    assert _run('column_float_products(sympy.zeros(0, 2)) == []') == 'True'
