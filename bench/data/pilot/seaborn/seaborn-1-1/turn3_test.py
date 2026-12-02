import importlib

_mod = importlib.import_module('seaborn.categorical_outline')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'from colorsys import rgb_to_hls\nimport matplotlib as mpl\nfrom seaborn._core.typing import default\nfrom seaborn.categorical import _CategoricalPlotter\nfrom seaborn.categorical_colors import palette_line_colors, resolve_line_color\nfrom seaborn.categorical_edges import limiting_hue_level\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run("explain_linecolor({'g': ['a', 'b', 'c'], 'v': [1, 2, 3]}, 'g', 'v', hue='g', palette=['red', 'black', 'white'])  # ('hue', 0.0, 'b')") == "('hue', 0.0, 'b')"

def test_call_1():
    assert _run("explain_linecolor({'g': ['a', 'b'], 'v': [1, 2]}, 'g', 'v', hue='g', palette=['red', 'blue'], fill=False)  # ('hue', 0.3, 'a')") == "('hue', 0.3, 'a')"

def test_call_2():
    assert _run("explain_linecolor({'g': ['a', 'b', 'c'], 'v': [1, 2, 3]}, 'g', 'v', hue='g', palette=['white', '#808080', 'white'], color='black')  # ('hue', 0.3012, 'b')") == "('hue', 0.3012, 'b')"

def test_call_3():
    assert _run("explain_linecolor({'g': ['a', 'b'], 'v': [1, 2]}, 'g', 'v', color='red', linecolor='k')  # ('explicit', None, None)") == "('explicit', None, None)"

def test_call_4():
    assert _run("explain_linecolor({'g': ['a', 'b'], 'v': [1, 2]}, 'g', 'v', color='red')  # ('color', 0.3, None)") == "('color', 0.3, None)"

def test_call_5():
    assert _run("explain_linecolor({'g': ['a', 'b'], 'v': [1, 2]}, 'g', 'v')  # ('cycle', 0.2482, None)") == "('cycle', 0.2482, None)"

def test_call_6():
    assert _run("rank_palette_edges({'warm': ['#ffff80', 'red'], 'mono': ['white', 'gray'], 'dark': ['black', 'navy']})  # [('dark', 0.0, 0), ('warm', 0.3, 1), ('mono', 0.3012, 1)]") == "[('dark', 0.0, 0), ('warm', 0.3, 1), ('mono', 0.3012, 1)]"

def test_call_7():
    assert _run("rank_palette_edges({'b': ['red', 'red'], 'a': ['#ff0000']})  # [('a', 0.3, 0), ('b', 0.3, 0)]") == "[('a', 0.3, 0), ('b', 0.3, 0)]"

def test_call_8():
    assert _run('rank_palette_edges({})  # []') == '[]'

def test_call_9():
    assert _run("lightness_margins({'g': ['a', 'b', 'c'], 'v': [1, 2, 3]}, 'g', 'v', 'g', palette=['red', 'black', 'white'])  # [('a', 0.3), ('b', 0.0), ('c', 0.6)]") == "[('a', 0.3), ('b', 0.0), ('c', 0.6)]"

def test_call_10():
    assert _run("lightness_margins({'g': ['a', 'b', 'c'], 'v': [1, 2, 3]}, 'g', 'v', 'g', palette=['red', 'black', 'white'], hue_order=['c', 'a', 'b'])  # [('c', 0.3), ('a', 0.0), ('b', 0.6)]") == "[('c', 0.3), ('a', 0.0), ('b', 0.6)]"

def test_call_11():
    assert _run("lightness_margins({'g': ['a', 'b'], 'v': [1, 2]}, 'g', 'v', 'g', palette=['red', 'blue'], fill=False)  # [('a', 0.0), ('b', 0.0)]") == "[('a', 0.0), ('b', 0.0)]"

def test_call_12():
    assert _run("lightness_margins({'g': ['a', 'b'], 'v': [1, 2]}, 'g', 'v', None)  # []") == '[]'
