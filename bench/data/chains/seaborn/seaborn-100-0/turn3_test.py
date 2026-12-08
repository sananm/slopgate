import importlib

_mod = importlib.import_module('seaborn.semantic_alignment')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'import warnings\nfrom types import SimpleNamespace\nimport pandas as pd\nfrom seaborn._base import HueMapping, SizeMapping, categorical_order, variable_type\nfrom seaborn.utils import remove_na\nfrom seaborn.size_semantics import size_lookup_table\nfrom seaborn.size_diagnostics import size_overflow_values\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run('hue_size_fractions([1, 2, 3], hue_norm=(0, 2))  # [(1, 0.5, 0.0), (2, 1.0, 0.5), (3, 1.5, 1.0)]') == '[(1, 0.5, 0.0), (2, 1.0, 0.5), (3, 1.5, 1.0)]'

def test_call_1():
    assert _run('hue_size_fractions([1, 2, 3], size_norm=(0, 2))  # [(1, 0.0, 0.5), (2, 0.5, 1.0), (3, 1.0, 1.0)]') == '[(1, 0.0, 0.5), (2, 0.5, 1.0), (3, 1.0, 1.0)]'

def test_call_2():
    assert _run('hue_size_fractions([1, 2, 3], sizes={1: 10, 2: 30, 3: 20}, size_norm=(1, 3))  # [(1, 0.0, 0.0), (2, 0.5, 1.0), (3, 1.0, 0.5)]') == '[(1, 0.0, 0.0), (2, 0.5, 1.0), (3, 1.0, 0.5)]'

def test_call_3():
    assert _run('hue_size_fractions([1, None, 3])  # [(1.0, 0.0, 0.0), (3.0, 1.0, 1.0)]') == '[(1.0, 0.0, 0.0), (3.0, 1.0, 1.0)]'

def test_call_4():
    assert _run("hue_size_fractions(['a', 'b'])  # []") == '[]'

def test_call_5():
    assert _run("size_list_cycles(['a', 'b', 'c'], [5, 10])  # [('a', 0, 5.0), ('b', 1, 10.0), ('c', 0, 5.0)]") == "[('a', 0, 5.0), ('b', 1, 10.0), ('c', 0, 5.0)]"

def test_call_6():
    assert _run('size_list_cycles([2, 1, 2], [4, 8, 16])  # [(1, 0, 4.0), (2, 1, 8.0)]') == '[(1, 0, 4.0), (2, 1, 8.0)]'

def test_call_7():
    assert _run("size_list_cycles(['x', 'y'], [3], order=['y', 'x', 'z'])  # [('y', 0, 3.0), ('x', 0, 3.0), ('z', 0, 3.0)]") == "[('y', 0, 3.0), ('x', 0, 3.0), ('z', 0, 3.0)]"

def test_call_8():
    assert _run("size_list_cycles(['b', None, 'a'], [1, 2])  # [('b', 0, 1.0), ('a', 1, 2.0)]") == "[('b', 0, 1.0), ('a', 1, 2.0)]"

def test_call_9():
    assert _run('size_list_cycles([None, None], [1, 2])  # []') == '[]'

def test_call_10():
    assert _run("hue_size_clip_conflicts([1, 2, 3], [0, 2, 4], hue_norm=(0, 4))  # [(0, 'size'), (4, 'size')]") == "[(0, 'size'), (4, 'size')]"

def test_call_11():
    assert _run("hue_size_clip_conflicts([1, 2, 3], [0, 2, 4], size_norm=(0, 4))  # [(0, 'hue'), (4, 'hue')]") == "[(0, 'hue'), (4, 'hue')]"

def test_call_12():
    assert _run("hue_size_clip_conflicts([1, 2, 3], [0, 4, None, 0.5], hue_norm=(0, 3))  # [(0, 'size'), (0.5, 'size')]") == "[(0, 'size'), (0.5, 'size')]"

def test_call_13():
    assert _run('hue_size_clip_conflicts([None, None], [1])  # []') == '[]'
