import importlib

_mod = importlib.import_module('sympy.polys.linear_block_structure')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'from sympy.abc import a, w, x, y, z\nfrom sympy.polys.linear_ring_solutions import parametric_unknowns\nfrom sympy.polys.solvers import _solve_lin_sys, sympy_eqs_to_ring\nfrom sympy.utilities.iterables import connected_components\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run("independent_blocks([x + y - 1, z - 2], [x, y, z])  # [('x', 'y'), ('z',)]") == "[('x', 'y'), ('z',)]"

def test_call_1():
    assert _run("independent_blocks([x - y, y - z], [w, x, y, z])  # [('w',), ('x', 'y', 'z')]") == "[('w',), ('x', 'y', 'z')]"

def test_call_2():
    assert _run("independent_blocks([a*x + y, z - a], [x, y, z])  # [('x', 'y'), ('z',)]") == "[('x', 'y'), ('z',)]"

def test_call_3():
    assert _run('independent_blocks([x + y - 1, x + y - 2], [x, y])  # None') == 'None'

def test_call_4():
    assert _run('independent_blocks([x - 1, 3], [x, y])  # None') == 'None'

def test_call_5():
    assert _run("block_solutions([x + y - 1, z - 2], [x, y, z])  # [(('x', 'y'), (('x', '1 - y'),)), (('z',), (('z', '2'),))]") == "[(('x', 'y'), (('x', '1 - y'),)), (('z',), (('z', '2'),))]"

def test_call_6():
    assert _run("block_solutions([x - y, x + y - 2], [x, y])  # [(('x', 'y'), (('x', '1'), ('y', '1')))]") == "[(('x', 'y'), (('x', '1'), ('y', '1')))]"

def test_call_7():
    assert _run("block_solutions([x + y - 1, x - y], [y, x])  # [(('y', 'x'), (('y', '1/2'), ('x', '1/2')))]") == "[(('y', 'x'), (('y', '1/2'), ('x', '1/2')))]"

def test_call_8():
    assert _run("block_solutions([a*x + y, z - a], [x, y, z])  # [(('x', 'y'), (('x', '-y/a'),)), (('z',), (('z', 'a'),))]") == "[(('x', 'y'), (('x', '-y/a'),)), (('z',), (('z', 'a'),))]"

def test_call_9():
    assert _run("block_solutions([x - y, y - z], [w, x, y, z])  # [(('w',), ()), (('x', 'y', 'z'), (('x', 'z'), ('y', 'z')))]") == "[(('w',), ()), (('x', 'y', 'z'), (('x', 'z'), ('y', 'z')))]"

def test_call_10():
    assert _run('block_solutions([x + y - 1, x + y - 2, z], [x, y, z])  # None') == 'None'

def test_call_11():
    assert _run("block_freedom([x + y - 1, z - 2], [x, y, z])  # [(('x', 'y'), ('y',)), (('z',), ())]") == "[(('x', 'y'), ('y',)), (('z',), ())]"

def test_call_12():
    assert _run("block_freedom([x - y, y - z], [w, x, y, z])  # [(('w',), ('w',)), (('x', 'y', 'z'), ('z',))]") == "[(('w',), ('w',)), (('x', 'y', 'z'), ('z',))]"

def test_call_13():
    assert _run("block_freedom([x + y - 1, x - y], [z, y, x])  # [(('z',), ('z',)), (('y', 'x'), ())]") == "[(('z',), ('z',)), (('y', 'x'), ())]"
