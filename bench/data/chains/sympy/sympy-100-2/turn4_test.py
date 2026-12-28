import importlib

_mod = importlib.import_module('sympy.printing.mathml_float_audit')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'import sympy\nfrom sympy.printing.mathml import MathMLContentPrinter\nfrom sympy.printing.mathml_rational_audit import numeric_tag_drift\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run("float_literal_grid(sympy.Matrix([[0.1, 1]]))  # [['0.10000000000000001', None]]") == "[['0.10000000000000001', None]]"

def test_call_1():
    assert _run("float_literal_grid(sympy.Matrix([[2.0, -0.25], [sympy.Symbol('x'), 1e20]]))  # [['2.0', '-0.25'], [None, '1.0e+20']]") == "[['2.0', '-0.25'], [None, '1.0e+20']]"

def test_call_2():
    assert _run("float_literal_grid(sympy.Matrix([[sympy.Float('0.1', 30)]]))  # [['0.1']]") == "[['0.0999999999999999999999999999999951']]"

def test_call_3():
    assert _run("float_literal_grid(sympy.Matrix([[0.0, 1/3]]))  # [['0.0', '0.33333333333333331']]") == "[['0.0', '0.33333333333333331']]"

def test_call_4():
    assert _run('float_literal_grid(sympy.zeros(2, 0))  # [[], []]') == '[[], []]'

def test_call_5():
    assert _run("piecewise_branch_tags(sympy.Piecewise((sympy.Symbol('x'), sympy.Symbol('x') < 0), (0, True)))  # [('piece', 'ci', 'lt'), ('otherwise', 'cn', None)]") == "[('piece', 'ci', 'lt'), ('otherwise', 'cn', None)]"

def test_call_6():
    assert _run("piecewise_branch_tags(sympy.Piecewise((sympy.Symbol('x')**2, sympy.Symbol('x') > 1), (sympy.sin(sympy.Symbol('x')), True)))  # [('piece', 'power', 'gt'), ('otherwise', 'sin', None)]") == "[('piece', 'power', 'gt'), ('otherwise', 'sin', None)]"

def test_call_7():
    assert _run("piecewise_branch_tags(sympy.Piecewise((sympy.S.Half, sympy.Eq(sympy.Symbol('x'), 1)), (sympy.I, True)))  # [('piece', 'divide', 'eq'), ('otherwise', 'imaginaryi', None)]") == "[('piece', 'divide', 'eq'), ('otherwise', 'imaginaryi', None)]"

def test_call_8():
    assert _run("piecewise_branch_tags(sympy.Piecewise((sympy.Symbol('x'), sympy.Symbol('x') < 0)))  # None") == 'None'

def test_call_9():
    assert _run("numeric_drift_summary(sympy.Matrix([[sympy.S.Half, 0.5]]))  # [(0, 0, 'tag'), (0, 1, 'text')]") == "[(0, 0, 'tag'), (0, 1, 'text')]"

def test_call_10():
    assert _run("numeric_drift_summary(sympy.Matrix([[sympy.Symbol('x'), 3], [sympy.I, sympy.oo]]))  # [(1, 0, 'tag')]") == "[(1, 0, 'tag')]"

def test_call_11():
    assert _run("numeric_drift_summary(sympy.Matrix([[sympy.Float('0.5', 1), 2.0]]))  # [(0, 1, 'text')]") == "[(0, 1, 'text')]"

def test_call_12():
    assert _run('numeric_drift_summary(sympy.zeros(0, 3))  # []') == '[]'
