import importlib

_mod = importlib.import_module('sympy.polys.linear_ring_solutions')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'from sympy.abc import a, x, y, z\nfrom sympy.polys.rings import PolyElement\nfrom sympy.polys.solvers import solve_lin_sys, sympy_eqs_to_ring\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run("solve_linear_exprs([x - y, x + y - 2], [x, y])  # [('x', '1'), ('y', '1')]") == "[('x', '1'), ('y', '1')]"

def test_call_1():
    assert _run("solve_linear_exprs([x + y - 3], [x, y])  # [('x', '3 - y')]") == "[('x', '3 - y')]"

def test_call_2():
    assert _run('solve_linear_exprs([x + y - 1, x + y - 2], [x, y])  # None') == 'None'

def test_call_3():
    assert _run("solve_linear_exprs([x - a*y, x + y - 1], [x, y])  # [('x', 'a/(a + 1)'), ('y', '1/(a + 1)')]") == "[('x', 'a/(a + 1)'), ('y', '1/(a + 1)')]"

def test_call_4():
    assert _run("solve_linear_exprs([0.5*x - 1], [x])  # [('x', '2.00000000000000')]") == "[('x', '2.00000000000000')]"

def test_call_5():
    assert _run("solve_linear_exprs([x - 1, 0], [x, y])  # [('x', '1')]") == "[('x', '1')]"

def test_call_6():
    assert _run("parametric_unknowns([x + y - 3], [x, y])  # ['y']") == "['y']"

def test_call_7():
    assert _run("parametric_unknowns([x - 1, y - 2], [x, y, z])  # ['z']") == "['z']"

def test_call_8():
    assert _run('parametric_unknowns([2], [x])  # None') == 'None'

def test_call_9():
    assert _run("linear_dependence_table([x + y - 3], [x, y])  # [('x', '3', (('y', '-1'),))]") == "[('x', '3', (('y', '-1'),))]"

def test_call_10():
    assert _run("linear_dependence_table([x - y, x + y - 2], [x, y])  # [('x', '1', ()), ('y', '1', ())]") == "[('x', '1', ()), ('y', '1', ())]"

def test_call_11():
    assert _run("linear_dependence_table([x - 2*z - 1, y + z], [x, y, z])  # [('x', '1', (('z', '2'),)), ('y', '0', (('z', '-1'),))]") == "[('x', '1', (('z', '2'),)), ('y', '0', (('z', '-1'),))]"

def test_call_12():
    assert _run("linear_dependence_table([x - a*y], [x, y])  # [('x', '0', (('y', 'a'),))]") == "[('x', '0', (('y', 'a'),))]"

def test_call_13():
    assert _run('linear_dependence_table([x + y - 1, x + y - 2], [x, y])  # None') == 'None'
