import importlib

_mod = importlib.import_module('sympy.polys.linear_singular_values')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'from sympy import S, solve\nfrom sympy.abc import a, b, x, y, z\nfrom sympy.polys.linear_augmented_form import block_matrix_solutions\nfrom sympy.polys.linear_sparse_solutions import block_singular_denominators\nfrom sympy.simplify.radsimp import denom, fraction\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run("block_value_fractions([a*x - 1, b*y - 2], [x, y]) == [(('x',), (('x', '1', 'a'),)), (('y',), (('y', '2', 'b'),))]") == 'True'

def test_call_1():
    assert _run("block_value_fractions([2*x - 1], [x]) == [(('x',), (('x', '1', '2'),))]") == 'True'

def test_call_2():
    assert _run("block_value_fractions([x + y - 1], [x, y]) == [(('x', 'y'), (('x', '1 - y', '1'),))]") == 'True'

def test_call_3():
    assert _run('block_value_fractions([x - 1, x - 2], [x]) is None') == 'True'

def test_call_4():
    assert _run("block_value_fractions([a*x - 1], [x, z]) == [(('x',), (('x', '1', 'a'),)), (('z',), ())]") == 'True'

def test_call_5():
    assert _run("singular_parameter_values([a*x - 1, (b - 1)*y - 2], [x, y]) == [(('x',), (('a', '0'),)), (('y',), (('b', '1'),))]") == 'True'

def test_call_6():
    assert _run("singular_parameter_values([x - 2], [x]) == [(('x',), ())]") == 'True'

def test_call_7():
    assert _run('singular_parameter_values([a*x - 1, x - 2], [x]) is None') == 'True'

def test_call_8():
    assert _run("singular_parameter_values([a*b*x - 1], [x]) == [(('x',), (('a', '0'), ('b', '0')))]") == 'True'

def test_call_9():
    assert _run("singular_parameter_values([(a - b)*x - 1], [x]) == [(('x',), (('a', 'b'), ('b', 'a')))]") == 'True'

def test_call_10():
    assert _run("regular_at_point([a*x - 1, (b - 1)*y - 2], [x, y], {a: 0, b: 2}) == [(('x',), False), (('y',), True)]") == 'True'

def test_call_11():
    assert _run("regular_at_point([a*x - 1], [x, z], {a: 3}) == [(('x',), True), (('z',), True)]") == 'True'

def test_call_12():
    assert _run('regular_at_point([x - 1, x - 2], [x], {}) is None') == 'True'

def test_call_13():
    assert _run("regular_at_point([x + y - 1], [x, y], {a: 0}) == [(('x', 'y'), True)]") == 'True'
