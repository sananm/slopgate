import importlib

_mod = importlib.import_module('seaborn.size_semantics')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'from types import SimpleNamespace\nimport numpy as np\nimport pandas as pd\nfrom seaborn._base import SizeMapping, variable_type\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run('size_lookup_table([3, 1, 2, 1])  # -> [(1, 1.0), (2, 1.5), (3, 2.0)]') == '[(1, 1.0), (2, 1.5), (3, 2.0)]'

def test_call_1():
    assert _run("size_lookup_table(['b', 'a', 'c', 'a'])  # -> [('b', 2.0), ('a', 1.5), ('c', 1.0)]") == "[('b', 2.0), ('a', 1.5), ('c', 1.0)]"

def test_call_2():
    assert _run("size_lookup_table(['b', 'a', 'c'], order=['c', 'a'])  # -> [('c', 2.0), ('a', 1.0)]") == "[('c', 2.0), ('a', 1.0)]"

def test_call_3():
    assert _run('size_lookup_table([10, 20, 30], sizes=[5, 7, 9])  # -> [(10, 5.0), (20, 7.0), (30, 9.0)]') == '[(10, 5.0), (20, 7.0), (30, 9.0)]'

def test_call_4():
    assert _run('size_lookup_table([0, 5, 10], sizes=(2, 6), norm=(4, 8))  # -> [(0, 2.0), (5, 3.0), (10, 6.0)]') == '[(0, 2.0), (5, 3.0), (10, 6.0)]'

def test_call_5():
    assert _run('size_lookup_table([None, None])  # -> []') == '[]'

def test_call_6():
    assert _run("size_lookup_table(['x', 'y', 'z'], sizes=[4, 8])  # -> [('x', 4.0), ('y', 8.0), ('z', 4.0)]") == "[('x', 4.0), ('y', 8.0), ('z', 4.0)]"

def test_call_7():
    assert _run("size_lookup_table(['p', 'q', 'r', 's'], size_range=(0, 3))  # -> [('p', 3.0), ('q', 2.0), ('r', 1.0), ('s', 0.0)]") == "[('p', 3.0), ('q', 2.0), ('r', 1.0), ('s', 0.0)]"

def test_call_8():
    assert _run('size_for_value([0, 10], 2.5)  # -> 1.25') == '1.25'

def test_call_9():
    assert _run('size_for_value([0, 10], 40)  # -> 2.0') == '2.0'

def test_call_10():
    assert _run("size_for_value(['a', 'b'], 'z')  # -> None") == 'None'

def test_call_11():
    assert _run('size_for_value([1, 2, 3], 2, sizes={1: 10, 3: 30}, norm=(1, 3))  # -> 20.0') == '20.0'

def test_call_12():
    assert _run('size_level_for([0, 5, 10], 3.0, sizes=(2, 6), norm=(0, 20))  # -> 5.0') == '5.0'

def test_call_13():
    assert _run("size_level_for(['a', 'b', 'c'], 1.9)  # -> 'a'") == "'a'"
