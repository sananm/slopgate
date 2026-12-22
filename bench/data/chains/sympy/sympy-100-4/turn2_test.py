import importlib

_mod = importlib.import_module('sympy.polys.gaussian_ground_content')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'from sympy.polys.domains import ZZ_I\nfrom sympy.polys.factortools import dmp_zz_i_factor\nfrom sympy.polys.ground_content_normalize import exact_ground_quotient, common_content\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run('gaussian_factor_list([(1, 0), (0, 2), (-1, 0)], 0)  # ((1, 0), [([(1, 0), (0, 1)], 2)])') == '((1, 0), [([(1, 0), (0, 1)], 2)])'

def test_call_1():
    assert _run('gaussian_factor_list([(0, 1), 1], 0)  # ((0, 1), [([(1, 0), (0, -1)], 1)])') == '((0, 1), [([(1, 0), (0, -1)], 1)])'

def test_call_2():
    assert _run('gaussian_factor_list([2, 1], 0)  # ((1, 0), [([(2, 0), (1, 0)], 1)])') == '((1, 0), [([(2, 0), (1, 0)], 1)])'

def test_call_3():
    assert _run('gaussian_factor_list([(3, 0)], 0)  # ((3, 0), [])') == '((3, 0), [])'

def test_call_4():
    assert _run('gaussian_factor_list([[1], [(0, 1), 0]], 1)  # ((1, 0), [([[(1, 0)], [(0, 1), (0, 0)]], 1)])') == '((1, 0), [([[(1, 0)], [(0, 1), (0, 0)]], 1)])'

def test_call_5():
    assert _run('divide_by_rational_integer([(2, 4), (6, 0)], 2, 0)  # [(1, 2), (3, 0)]') == '[(1, 2), (3, 0)]'

def test_call_6():
    assert _run('divide_by_rational_integer([(2, 3), (6, 0)], 2, 0)  # None') == 'None'

def test_call_7():
    assert _run('divide_by_rational_integer([(1, 1)], 0, 0)  # None') == 'None'

def test_call_8():
    assert _run('divide_by_rational_integer([[(4, 0)], [(0, -6), 0]], 2, 1)  # [[(2, 0)], [(0, -3), (0, 0)]]') == '[[(2, 0)], [(0, -3), (0, 0)]]'

def test_call_9():
    assert _run('divide_by_rational_integer([(3, 0), (0, -6)], -3, 0)  # [(-1, 0), (0, 2)]') == '[(-1, 0), (0, 2)]'

def test_call_10():
    assert _run('rational_integer_content([(-4, 6), (8, 0)], 0)  # (2, [(-2, 3), (4, 0)])') == '(2, [(-2, 3), (4, 0)])'

def test_call_11():
    assert _run('rational_integer_content([(0, 2), (0, 4)], 0)  # (2, [(0, 1), (0, 2)])') == '(2, [(0, 1), (0, 2)])'

def test_call_12():
    assert _run('rational_integer_content([[]], 1)  # (0, [[]])') == '(0, [[]])'

def test_call_13():
    assert _run('rational_integer_content([[(6, 0)], [(0, 9), 3]], 1)  # (3, [[(2, 0)], [(0, 3), (1, 0)]])') == '(3, [[(2, 0)], [(0, 3), (1, 0)]])'
