import importlib

_mod = importlib.import_module('seaborn.size_diagnostics')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'from types import SimpleNamespace\nimport numpy as np\nimport pandas as pd\nfrom seaborn._base import SizeMapping, variable_type\nfrom seaborn.utils import remove_na\nfrom seaborn.size_semantics import size_lookup_table, size_for_value, size_level_for\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run('size_roundtrip_mismatches([1, 2, 3, 4, 5], norm=(2, 4))  # -> [(1, 2.0), (5, 4.0)]') == '[(1, 2.0), (5, 4.0)]'

def test_call_1():
    assert _run('size_roundtrip_mismatches([1, None, 3, 4], norm=(2, 3))  # -> [(1.0, 2.0), (4.0, 3.0)]') == '[(1.0, 2.0), (4.0, 3.0)]'

def test_call_2():
    assert _run('size_roundtrip_mismatches([1, 2, 3], sizes={1: 10, 2: 30, 3: 20}, norm=(1, 3))  # -> [(2, 3.0), (3, 2.0)]') == '[(2, 3.0), (3, 2.0)]'

def test_call_3():
    assert _run("size_roundtrip_mismatches(['x', 'y', 'z'], sizes=[3, 3, 1])  # -> [('y', 'x')]") == "[('y', 'x')]"

def test_call_4():
    assert _run("size_roundtrip_mismatches(['a', 'b', 'a', 'c'])  # -> []") == '[]'

def test_call_5():
    assert _run('size_roundtrip_mismatches([None, None])  # -> []') == '[]'

def test_call_6():
    assert _run("size_rank_levels(['b', 'a', 'c'])  # -> [('b', 1), ('a', 2), ('c', 3)]") == "[('b', 1), ('a', 2), ('c', 3)]"

def test_call_7():
    assert _run('size_rank_levels([3, 1, 2])  # -> [(1, 3), (2, 2), (3, 1)]') == '[(1, 3), (2, 2), (3, 1)]'

def test_call_8():
    assert _run("size_rank_levels(['a', 'b', 'c'], order=['c', 'a', 'b'])  # -> [('c', 1), ('a', 2), ('b', 3)]") == "[('c', 1), ('a', 2), ('b', 3)]"

def test_call_9():
    assert _run("size_rank_levels(['p', 'q', 'r'], sizes=[2, 1, 2])  # -> [('p', 1), ('q', 2), ('r', 1)]") == "[('p', 1), ('q', 2), ('r', 1)]"

def test_call_10():
    assert _run('size_overflow_values([1, 2, 3], [0, 2, None, 5])  # -> [0, 5]') == '[0, 5]'

def test_call_11():
    assert _run('size_overflow_values([1, 2, 3], [1, 3, 5], norm=(2, 4))  # -> [1, 5]') == '[1, 5]'

def test_call_12():
    assert _run("size_overflow_values(['a', 'b'], ['a', 'z', None, 'b', 'z'])  # -> ['z', 'z']") == "['z', 'z']"

def test_call_13():
    assert _run('size_overflow_values([1, 2], [4, 5, 1], sizes={1: 10, 2: 20, 5: 30})  # -> [4]') == '[4]'

def test_call_14():
    assert _run("size_overflow_values([None], ['a', None])  # -> ['a']") == "['a']"
