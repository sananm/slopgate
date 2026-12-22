import importlib

_mod = importlib.import_module('sympy.polys.linear_sparse_solutions')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'from sympy import S, simplify\nfrom sympy.abc import a, w, x, y, z\nfrom sympy.polys.linear_augmented_form import block_matrix_solutions\nfrom sympy.polys.solvers import eqs_to_matrix, sympy_eqs_to_ring\nfrom sympy.solvers.solvers import denoms, minsolve_linear_system, solve_linear_system\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run("sparse_block_solutions([x + y - 2], [x, y])  # -> [(('x', 'y'), (('x', '0'), ('y', '2')))]") == "[(('x', 'y'), (('x', '0'), ('y', '2')))]"

def test_call_1():
    assert _run("sparse_block_solutions([x + y - 2], [x, y], quick=True)  # -> [(('x', 'y'), (('x', '0'), ('y', '2')))]") == "[(('x', 'y'), (('x', '0'), ('y', '2')))]"

def test_call_2():
    assert _run("sparse_block_solutions([x + y + z - 1], [x, y, z])  # -> [(('x', 'y', 'z'), (('x', '0'), ('y', '1'), ('z', '0')))]") == "[(('x', 'y', 'z'), (('x', '0'), ('y', '1'), ('z', '0')))]"

def test_call_3():
    assert _run("sparse_block_solutions([x + y, w - 3], [w, x, y])  # -> [(('w',), (('w', '3'),)), (('x', 'y'), (('x', '-1'), ('y', '1')))]") == "[(('w',), (('w', '3'),)), (('x', 'y'), (('x', '-1'), ('y', '1')))]"

def test_call_4():
    assert _run("sparse_block_solutions([x - 1], [x, y])  # -> [(('x',), (('x', '1'),)), (('y',), (('y', '0'),))]") == "[(('x',), (('x', '1'),)), (('y',), (('y', '0'),))]"

def test_call_5():
    assert _run('sparse_block_solutions([x - 1, x + 1], [x])  # -> None') == 'None'

def test_call_6():
    assert _run("particular_solution_checks([x + y - 2], [x, y])  # -> [(('x', 'y'), True, True, True)]") == "[(('x', 'y'), True, True, True)]"

def test_call_7():
    assert _run("particular_solution_checks([x - 1], [x, y])  # -> [(('x',), True, True, True), (('y',), True, True, True)]") == "[(('x',), True, True, True), (('y',), True, True, True)]"

def test_call_8():
    assert _run('particular_solution_checks([x - 1, x + 1], [x])  # -> None') == 'None'

def test_call_9():
    assert _run("block_singular_denominators([a*x + y - 1, x - y], [x, y])  # -> [(('x', 'y'), ('a + 1',))]") == "[(('x', 'y'), ('a + 1',))]"

def test_call_10():
    assert _run("block_singular_denominators([2*x - 1], [x])  # -> [(('x',), ())]") == "[(('x',), ())]"

def test_call_11():
    assert _run("block_singular_denominators([a*x - 1, y - 2], [x, y])  # -> [(('x',), ('a',)), (('y',), ())]") == "[(('x',), ('a',)), (('y',), ())]"

def test_call_12():
    assert _run("block_singular_denominators([a*x + a*y - 1], [x, y])  # -> [(('x', 'y'), ('a',))]") == "[(('x', 'y'), ('a',))]"

def test_call_13():
    assert _run('block_singular_denominators([x - 1, x + 1], [x])  # -> None') == 'None'
