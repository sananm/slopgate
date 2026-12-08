import importlib

_mod = importlib.import_module('seaborn.dual_semantics')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'from types import SimpleNamespace\nimport numpy as np\nimport pandas as pd\nimport matplotlib as mpl\nfrom seaborn._base import HueMapping, SizeMapping, variable_type\nfrom seaborn.utils import remove_na\nfrom seaborn.size_semantics import size_for_value\nfrom seaborn.semantic_alignment import hue_size_fractions\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run('swatch_table([0, 4], [0, 1, 2, 3, 4, 8, -4], palette="blend:#000000,#ffffff")  # -> [(0, \'#000000\', 1.0), (1, \'#404040\', 1.25), (2, \'#808080\', 1.5), (3, \'#c0c0c0\', 1.75), (4, \'#ffffff\', 2.0), (8, \'#ffffff\', 2.0), (-4, \'#000000\', 1.0)]') == "[(0, '#000000', 1.0), (1, '#404040', 1.25), (2, '#808080', 1.5), (3, '#c0c0c0', 1.75), (4, '#ffffff', 2.0), (8, '#ffffff', 2.0), (-4, '#000000', 1.0)]"

def test_call_1():
    assert _run('swatch_table([0, 4], [0, 4, 8], palette="blend:#000000,#ffffff", hue_norm=(0, 8))  # -> [(0, \'#000000\', 1.0), (4, \'#808080\', 2.0), (8, \'#ffffff\', 2.0)]') == "[(0, '#000000', 1.0), (4, '#808080', 2.0), (8, '#ffffff', 2.0)]"

def test_call_2():
    assert _run('swatch_table([0, 4], [1], palette="blend:#000000,#ffffff", sizes=(2, 10))  # -> [(1, \'#404040\', 4.0)]') == "[(1, '#404040', 4.0)]"

def test_call_3():
    assert _run('swatch_table(["a", "b"], ["a"])  # -> []') == '[]'

def test_call_4():
    assert _run('swatch_table([], [1])  # -> []') == '[]'

def test_call_5():
    assert _run('scale_offsets([0, 10], [0, 5, 10], sizes={0: 5, 10: 1}, size_norm=(0, 10))  # -> [(0, 0.0, 1.0, -1.0), (5, 0.5, 0.5, 0.0), (10, 1.0, 0.0, 1.0)]') == '[(0, 0.0, 1.0, -1.0), (5, 0.5, 0.5, 0.0), (10, 1.0, 0.0, 1.0)]'

def test_call_6():
    assert _run('scale_offsets([0, 4], [-4, 2, 8])  # -> [(-4, -1.0, 0.0, -1.0), (2, 0.5, 0.5, 0.0), (8, 2.0, 1.0, 1.0)]') == '[(-4, -1.0, 0.0, -1.0), (2, 0.5, 0.5, 0.0), (8, 2.0, 1.0, 1.0)]'

def test_call_7():
    assert _run('scale_offsets([0, 4], [2, 4], hue_norm=(0, 8))  # -> [(2, 0.25, 0.5, -0.25), (4, 0.5, 1.0, -0.5)]') == '[(2, 0.25, 0.5, -0.25), (4, 0.5, 1.0, -0.5)]'

def test_call_8():
    assert _run('scale_offsets([0, 4], [None, 1])  # -> [(1, 0.25, 0.25, 0.0)]') == '[(1, 0.25, 0.25, 0.0)]'

def test_call_9():
    assert _run('scale_offsets([0, 4], [2], sizes=[1, 2])  # -> []') == '[]'

def test_call_10():
    assert _run('scale_offsets([1, 3], [2], sizes=(2.0, 2.0))  # -> [(2, 0.5, 0.0, 0.5)]') == '[(2, 0.5, 0.0, 0.5)]'

def test_call_11():
    assert _run('most_divergent_level([0, 4], palette="blend:#000000,#ffffff", hue_norm=(0, 8))  # -> (4, \'#808080\', 2.0, -0.5)') == "(4, '#808080', 2.0, -0.5)"

def test_call_12():
    assert _run('most_divergent_level([0, 10], palette="blend:#000000,#ffffff", sizes={0: 5, 10: 1}, size_norm=(0, 10))  # -> (0, \'#000000\', 5.0, -1.0)') == "(0, '#000000', 5.0, -1.0)"

def test_call_13():
    assert _run('most_divergent_level(["a", "b"])  # -> None') == 'None'
