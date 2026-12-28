import importlib

_mod = importlib.import_module('sympy.printing.mathml_matrix_audit')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'from xml.dom import minidom\nimport sympy\nfrom sympy.printing.mathml import mathml\nfrom sympy.matrices.expressions.transpose import Transpose\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run("content_matrix_cells(sympy.Matrix([[1, 2], [3, 4]]))  # [['cn:1', 'cn:2'], ['cn:3', 'cn:4']]") == "[['cn:1', 'cn:2'], ['cn:3', 'cn:4']]"

def test_call_1():
    assert _run("content_matrix_cells(sympy.Matrix([[sympy.Symbol('x'), 0], [-3, sympy.Symbol('x') + 1]]))  # [['ci:x', 'cn:0'], ['cn:-3', 'apply']]") == "[['ci:x', 'cn:0'], ['cn:-3', 'apply']]"

def test_call_2():
    assert _run("content_matrix_cells(sympy.Matrix([[1, 2, 3]]).T)  # [['cn:1'], ['cn:2'], ['cn:3']]") == "[['cn:1'], ['cn:2'], ['cn:3']]"

def test_call_3():
    assert _run('content_matrix_cells(sympy.zeros(0, 3))  # []') == '[]'

def test_call_4():
    assert _run('content_matrix_cells(sympy.zeros(3, 0))  # [[], [], []]') == '[[], [], []]'

def test_call_5():
    assert _run("content_matrix_cells(sympy.Matrix([[-sympy.Symbol('x')]]))  # [['apply']]") == "[['apply']]"

def test_call_6():
    assert _run('transpose_rows_agree(sympy.Matrix([[1, 2, 3], [4, 5, 6]]))  # (2, 3, True)') == '(2, 3, True)'

def test_call_7():
    assert _run('transpose_rows_agree(sympy.zeros(0, 3))  # (0, 3, True)') == '(0, 3, True)'

def test_call_8():
    assert _run("transpose_rows_agree(sympy.Matrix([[sympy.Symbol('x'), 1]]))  # (1, 2, True)") == '(1, 2, True)'

def test_call_9():
    assert _run("transpose_markup_shape(sympy.MatrixSymbol('A', 2, 2))  # ('mi', 'T', 1)") == "('mi', 'T', 1)"

def test_call_10():
    assert _run("transpose_markup_shape(sympy.Transpose(sympy.MatrixSymbol('A', 2, 2)))  # ('mrow', 'T', 3)") == "('mrow', 'T', 3)"

def test_call_11():
    assert _run("transpose_markup_shape(sympy.ImmutableMatrix([[1, 2]]))  # ('mrow', 'T', 3)") == "('mrow', 'T', 3)"
