import importlib

_mod = importlib.import_module('seaborn.categorical_contrast')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'from colorsys import rgb_to_hls\nimport matplotlib as mpl\nfrom matplotlib.figure import Figure\nfrom seaborn.categorical import _CategoricalPlotter\nfrom seaborn.categorical_colors import resolve_line_color\nfrom seaborn.categorical_edges import limiting_hue_level\nfrom seaborn.categorical_outline import explain_linecolor\nfrom seaborn.utils import _default_color\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run("fill_edge_contrast({'x': ['a', 'a', 'b', 'b'], 'y': [1, 2, 3, 4], 'h': ['p', 'q', 'p', 'q']}, 'x', 'y', hue='h', palette=['red', 'navy'])  # -> [('p', 0.5, 0.3494), ('q', 0.251, 0.1004)]") == "[('p', 0.5, 0.3494), ('q', 0.251, 0.1004)]"

def test_call_1():
    assert _run("fill_edge_contrast({'x': ['a', 'a', 'b', 'b'], 'y': [1, 2, 3, 4], 'h': ['p', 'q', 'p', 'q']}, 'x', 'y', hue='h', palette=['navy', 'navy'], color='white')  # -> [('p', 0.251, 0.1004), ('q', 0.251, 0.1004)]") == "[('p', 0.251, 0.1004), ('q', 0.251, 0.1004)]"

def test_call_2():
    assert _run("fill_edge_contrast({'x': ['a', 'b'], 'y': [1, 2]}, 'x', 'y', color='white')  # -> [(None, 1.0, 0.4)]") == '[(None, 1.0, 0.4)]'

def test_call_3():
    assert _run("fill_edge_contrast({'x': ['a', 'b'], 'y': [1, 2]}, 'x', 'y', color='navy', fill=False)  # -> [(None, 0.251, 0.1004)]") == '[(None, 0.251, 0.1004)]'

def test_call_4():
    assert _run("fill_edge_contrast({'x': ['a', 'b'], 'y': [1, 2]}, 'x', 'y')  # -> [(None, 0.4137, 0.1655)]") == '[(None, 0.4137, 0.1655)]'

def test_call_5():
    assert _run("group_linecolor_specs({'x': ['a', 'a', 'b', 'b'], 'y': [1, 2, 3, 4], 'h': ['p', 'q', 'p', 'q']}, 'x', 'y', [{}, {'color': 'red'}, {'hue': 'h', 'color': 'red'}, {'linecolor': 'k'}, {'linecolor': None, 'color': 'navy'}])  # -> {'color': [1, 4], 'cycle': [0], 'explicit': [3], 'hue': [2]}") == "{'color': [1, 4], 'cycle': [0], 'explicit': [3], 'hue': [2]}"

def test_call_6():
    assert _run("group_linecolor_specs({'x': ['a', 'b'], 'y': [1, 2]}, 'x', 'y', [])  # -> {}") == '{}'

def test_call_7():
    assert _run("outline_succession({'x': ['a', 'b', 'c'], 'y': [1, 2, 3], 'h': ['p', 'q', 'r']}, 'x', 'y', 'h', palette=['red', 'navy', '#808080'])  # -> [('q', 0.1506), ('p', 0.3), ('r', 0.3012)]") == "[('q', 0.1506), ('p', 0.3), ('r', 0.3012)]"

def test_call_8():
    assert _run("outline_succession({'x': ['a', 'b', 'c'], 'y': [1, 2, 3], 'h': ['p', 'q', 'r']}, 'x', 'y', 'h', palette=['red', 'navy', '#808080'], hue_order=['r', 'q', 'p'])  # -> [('q', 0.1506), ('r', 0.3), ('p', 0.3012)]") == "[('q', 0.1506), ('r', 0.3), ('p', 0.3012)]"

def test_call_9():
    assert _run("outline_succession({'x': ['a', 'b', 'c'], 'y': [1, 2, 3], 'h': ['p', 'q', 'r']}, 'x', 'y', 'h', palette=['navy', 'navy', 'red'], fill=False)  # -> [('p', 0.1506), ('q', 0.1506), ('r', 0.3)]") == "[('p', 0.1506), ('q', 0.1506), ('r', 0.3)]"

def test_call_10():
    assert _run("outline_succession({'x': ['a', 'b'], 'y': [1, 2]}, 'x', 'y', None)  # -> []") == '[]'
