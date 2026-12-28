import importlib

_mod = importlib.import_module('seaborn._core.interval_levels')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'import numpy as np\nimport pandas as pd\nfrom seaborn._core.properties import PROPERTIES\nfrom seaborn._core.rules import categorical_order\nfrom seaborn._core.scales import Boolean, Nominal\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run("level_values(['b', 'a', 'b', 'c'], 'pointsize')  # [('b', 8.0), ('a', 5.831), ('c', 2.0)]") == "[('b', 8.0), ('a', 5.831), ('c', 2.0)]"

def test_call_1():
    assert _run("level_values(['x', 'y'], 'alpha')  # [('x', 0.95), ('y', 0.3)]") == "[('x', 0.95), ('y', 0.3)]"

def test_call_2():
    assert _run("level_values([3, 1, 2, 1], 'stroke', [10, 20])  # [(1, 10.0), (2, 20.0), (3, 10.0)]") == '[(1, 10.0), (2, 20.0), (3, 10.0)]'

def test_call_3():
    assert _run("level_values([True, False, True], 'alpha')  # [(True, 0.95), (False, 0.3)]") == '[(True, 0.95), (False, 0.3)]'

def test_call_4():
    assert _run("level_values([1.0, 3.0, 2.0], 'pointsize')  # [(1.0, 2.0), (2.0, 5.831), (3.0, 8.0)]") == '[(1.0, 2.0), (2.0, 5.831), (3.0, 8.0)]'

def test_call_5():
    assert _run("level_values(['a', 'b'], 'alpha', (0.1, 0.5))  # [('a', 0.5), ('b', 0.1)]") == "[('a', 0.5), ('b', 0.1)]"

def test_call_6():
    assert _run("level_values(['lo', 'hi'], 'pointsize', {'lo': 3, 'hi': 9})  # [('lo', 3.0), ('hi', 9.0)]") == "[('lo', 3.0), ('hi', 9.0)]"

def test_call_7():
    assert _run("level_values([], 'alpha')  # []") == '[]'

def test_call_8():
    assert _run("mapped_column(['b', None, 'a', 'b'], 'alpha')  # [0.95, None, 0.3, 0.95]") == '[0.95, None, 0.3, 0.95]'

def test_call_9():
    assert _run("mapped_column([2, 4, 3], 'stroke')  # [0.25, 2.5, 1.375]") == '[0.25, 2.5, 1.375]'

def test_call_10():
    assert _run("mapped_column([False, True], 'pointsize')  # [2.0, 8.0]") == '[2.0, 8.0]'

def test_call_11():
    assert _run("extreme_levels(['b', 'a', 'c'], 'pointsize')  # ('b', 'c')") == "('b', 'c')"

def test_call_12():
    assert _run("extreme_levels([5, 7, 6], 'alpha', [0.2, 0.9, 0.5])  # (6, 5)") == '(6, 5)'

def test_call_13():
    assert _run("extreme_levels([1.5, 0.5, 1.0], 'alpha')  # (1.5, 0.5)") == '(1.5, 0.5)'
