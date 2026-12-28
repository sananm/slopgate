import importlib

_mod = importlib.import_module('sympy.polys.linear_augmented_form')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'from sympy.abc import a, w, x, y, z\nfrom sympy.polys.linear_block_structure import block_solutions\nfrom sympy.polys.solvers import _solve_lin_sys_component, eqs_to_matrix, sympy_eqs_to_ring\nfrom sympy.solvers.solvers import solve_linear_system\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run("augmented_rows([x + y - 3, x - y - 1], [x, y])  # -> [('1', '1', '3'), ('1', '-1', '1')]") == "[('1', '1', '3'), ('1', '-1', '1')]"

def test_call_1():
    assert _run("augmented_rows([2*x - 4, z + 1], [x, y, z])  # -> [('2', '0', '0', '4'), ('0', '0', '1', '-1')]") == "[('2', '0', '0', '4'), ('0', '0', '1', '-1')]"

def test_call_2():
    assert _run("augmented_rows([x + y, x - x], [x, y])  # -> [('1', '1', '0')]") == "[('1', '1', '0')]"

def test_call_3():
    assert _run('augmented_rows([x + 1, x - x + 2], [x])  # -> None') == 'None'

def test_call_4():
    assert _run("augmented_rows([a*x + y - a], [x, y])  # -> [('a', '1', 'a')]") == "[('a', '1', 'a')]"

def test_call_5():
    assert _run("augmented_rows([0.5*x - 1], [x])  # -> [('0.500000000000000', '1.00000000000000')]") == "[('0.500000000000000', '1.00000000000000')]"

def test_call_6():
    assert _run("pivot_unknowns([x + y - 2], [x, y])  # -> ['x']") == "['x']"

def test_call_7():
    assert _run("pivot_unknowns([x + y - 3, x - y - 1], [x, y])  # -> ['x', 'y']") == "['x', 'y']"

def test_call_8():
    assert _run('pivot_unknowns([x + y - 1, x + y - 2], [x, y])  # -> None') == 'None'

def test_call_9():
    assert _run("pivot_unknowns([y + z, x - x], [x, y, z])  # -> ['y']") == "['y']"

def test_call_10():
    assert _run("block_matrix_solutions([x + y - 3, x - y - 1, z - 5], [x, y, z])  # -> [(('x', 'y'), (('x', '2'), ('y', '1')), True), (('z',), (('z', '5'),), True)]") == "[(('x', 'y'), (('x', '2'), ('y', '1')), True), (('z',), (('z', '5'),), True)]"

def test_call_11():
    assert _run("block_matrix_solutions([x + y - 2], [x, y, z])  # -> [(('x', 'y'), (('x', '2 - y'),), True), (('z',), (), True)]") == "[(('x', 'y'), (('x', '2 - y'),), True), (('z',), (), True)]"

def test_call_12():
    assert _run('block_matrix_solutions([x + y - 1, x + y - 2], [x, y])  # -> None') == 'None'

def test_call_13():
    assert _run("block_matrix_solutions([a*x - 1, y - a], [x, y])  # -> [(('x',), (('x', '1/a'),), True), (('y',), (('y', 'a'),), True)]") == "[(('x',), (('x', '1/a'),), True), (('y',), (('y', 'a'),), True)]"
