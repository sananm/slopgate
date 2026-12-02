import importlib

_mod = importlib.import_module('seaborn.categorical_colors')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'import warnings\nimport pandas as pd\nimport matplotlib as mpl\nfrom matplotlib.figure import Figure\nfrom seaborn.categorical import _CategoricalPlotter\nfrom seaborn.utils import _default_color\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run("resolve_line_color({'g': ['a', 'b'], 'v': [1, 2]}, 'g', 'v', color='red')  # -> (0.3, 0.3, 0.3)") == '(0.3, 0.3, 0.3)'

def test_call_1():
    assert _run("resolve_line_color({'g': ['a', 'b'], 'v': [1, 2]}, 'g', 'v', color='white', saturation=0.5)  # -> (0.6, 0.6, 0.6)") == '(0.6, 0.6, 0.6)'

def test_call_2():
    assert _run("resolve_line_color({'g': ['a', 'b'], 'v': [1, 2]}, 'g', 'v', hue='g', palette=['white', 'black'])  # -> (0.0, 0.0, 0.0)") == '(0.0, 0.0, 0.0)'

def test_call_3():
    assert _run("resolve_line_color({'g': ['a', 'b'], 'v': [1, 2]}, 'g', 'v', color='red', linecolor='k')  # -> 'k'") == "'k'"

def test_call_4():
    assert _run("resolve_line_color({'g': ['a', 'b'], 'v': [1, 2]}, 'g', 'v', color=(0, 0, 0.5), linecolor='gray')  # -> (0.15, 0.15, 0.15)") == '(0.15, 0.15, 0.15)'

def test_call_5():
    assert _run("resolve_line_color({'g': ['a', 'b'], 'v': [1, 2]}, 'g', 'v', hue='g', palette={'a': 'white', 'b': (0, 0, 0.5)}, color='black')  # -> (0.15, 0.15, 0.15)") == '(0.15, 0.15, 0.15)'

def test_call_6():
    assert _run("palette_line_colors({'warm': ['red', 'white'], 'dark': ['black', 'red'], 'pale': ['white']})  # -> [('dark', 0.0), ('warm', 0.3), ('pale', 0.6)]") == "[('dark', 0.0), ('warm', 0.3), ('pale', 0.6)]"

def test_call_7():
    assert _run("palette_line_colors({'b': ['blue', 'blue'], 'a': ['red', 'lime']}, saturation=0.5)  # -> [('a', 0.3), ('b', 0.3)]") == "[('a', 0.3), ('b', 0.3)]"

def test_call_8():
    assert _run('palette_line_colors({})  # -> []') == '[]'

def test_call_9():
    assert _run("saturation_sweep('red', [1, 0.5, 0])  # -> [(1, (1.0, 0.0, 0.0), 0.3), (0.5, (0.75, 0.25, 0.25), 0.3), (0, (0.5, 0.5, 0.5), 0.3)]") == '[(1, (1.0, 0.0, 0.0), 0.3), (0.5, (0.75, 0.25, 0.25), 0.3), (0, (0.5, 0.5, 0.5), 0.3)]'

def test_call_10():
    assert _run("saturation_sweep('blue', [0.75], fill=False)  # -> [(0.75, (0.0, 0.0, 1.0), 0.3)]") == '[(0.75, (0.0, 0.0, 1.0), 0.3)]'

def test_call_11():
    assert _run("saturation_sweep('blue', [0.75])  # -> [(0.75, (0.125, 0.125, 0.875), 0.3)]") == '[(0.75, (0.125, 0.125, 0.875), 0.3)]'

def test_call_12():
    assert _run("saturation_sweep('white', [])  # -> []") == '[]'
