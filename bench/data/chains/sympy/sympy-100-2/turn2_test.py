import importlib

_mod = importlib.import_module('sympy.printing.mathml_entry_audit')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'from xml.dom import minidom\nimport sympy\nfrom sympy.printing.mathml import MathMLContentPrinter\nfrom sympy.printing.mathml_matrix_audit import content_matrix_cells\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run('fraction_grid(sympy.Matrix([[1, sympy.Rational(-1, 2)], [sympy.Rational(3, 4), 0]]))  # [[(1, 1), (-1, 2)], [(3, 4), (0, 1)]]') == '[[(1, 1), (-1, 2)], [(3, 4), (0, 1)]]'

def test_call_1():
    assert _run("fraction_grid(sympy.Matrix([[sympy.Symbol('x') / 2, sympy.pi]]))  # [[None, None]]") == '[[None, None]]'

def test_call_2():
    assert _run("fraction_grid(sympy.Matrix([[-7, sympy.Symbol('x')]]))  # [[(-7, 1), None]]") == '[[(-7, 1), None]]'

def test_call_3():
    assert _run('fraction_grid(sympy.Matrix(0, 3, []))  # []') == '[]'

def test_call_4():
    assert _run('fraction_grid(sympy.Matrix(2, 0, []))  # [[], []]') == '[[], []]'

def test_call_5():
    assert _run("tag_mismatches(sympy.Matrix([[sympy.Symbol('x') + 1, sympy.Symbol('x') - 1]]))  # [(0, 1, 'plus', 'minus')]") == "[(0, 1, 'plus', 'minus')]"

def test_call_6():
    assert _run("tag_mismatches(sympy.Matrix([[3, sympy.Rational(1, 2)], [-sympy.Symbol('x'), sympy.sin(sympy.Symbol('x'))]]))  # [(0, 1, 'cn', 'divide'), (1, 0, 'times', 'minus')]") == "[(0, 1, 'cn', 'divide'), (1, 0, 'times', 'minus')]"

def test_call_7():
    assert _run("tag_mismatches(sympy.Matrix([[sympy.E, sympy.pi, sympy.Symbol('y')]]))  # [(0, 0, 'exp1', 'exponentiale')]") == "[(0, 0, 'exp1', 'exponentiale')]"

def test_call_8():
    assert _run('tag_mismatches(sympy.Matrix(0, 0, []))  # []') == '[]'

def test_call_9():
    assert _run("operator_census(sympy.Matrix([[1, sympy.Symbol('x') - 1], [sympy.Rational(1, 2), 1]]))  # [('cn:1', 2), ('apply:minus', 1), ('apply:divide', 1)]") == "[('cn:1', 2), ('apply:minus', 1), ('apply:divide', 1)]"

def test_call_10():
    assert _run("operator_census(sympy.Matrix([[sympy.Symbol('x') ** 2, sympy.Symbol('x') * sympy.Symbol('y'), sympy.E]]))  # [('apply:power', 1), ('apply:times', 1), ('exponentiale', 1)]") == "[('apply:power', 1), ('apply:times', 1), ('exponentiale', 1)]"

def test_call_11():
    assert _run('operator_census(sympy.Matrix(2, 0, []))  # []') == '[]'
