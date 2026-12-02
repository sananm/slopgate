import importlib

_mod = importlib.import_module('seaborn.categorical_edges')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'from colorsys import rgb_to_hls\nimport matplotlib as mpl\nfrom matplotlib.figure import Figure\nfrom seaborn._core.typing import default\nfrom seaborn.categorical import _CategoricalPlotter\nfrom seaborn.categorical_colors import palette_line_colors\nfrom seaborn.utils import _default_color\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run("limiting_hue_level(dict(g=['a','b','c'], v=[1,2,3], h=['a','b','c']), 'g', 'v', 'h', palette=['#ffffff', '#000080', '#ff0000'])  # -> 'b'") == "'b'"

def test_call_1():
    assert _run("limiting_hue_level(dict(g=['a','b','c'], v=[1,2,3], h=['a','b','c']), 'g', 'v', 'h', palette=['#000080', '#ffffff', '#ff0000'], hue_order=['c','b','a'])  # -> 'c'") == "'c'"

def test_call_2():
    assert _run("limiting_hue_level(dict(g=['a','b','c'], v=[1,2,3], h=['a','b','c']), 'g', 'v', 'h', palette=['#ff0000', '#00ff00', '#0000ff'], fill=False)  # -> 'a'") == "'a'"

def test_call_3():
    assert _run("limiting_hue_level(dict(g=['a','b','c'], v=[1,2,3], h=['a','b','c']), 'g', 'v', 'h', palette={'a': '#808080', 'b': '#404040', 'c': '#ff00ff'})  # -> 'b'") == "'b'"

def test_call_4():
    assert _run("limiting_hue_level(dict(g=['a','b'], v=[1,2]), 'g', 'v', None)  # -> None") == 'None'

def test_call_5():
    assert _run("edge_gray_bands({'mono': ['#000000'], 'navy': ['#000080', '#ffffff'], 'warm': ['#ff0000', '#ffffff'], 'pale': ['#ffffff', '#ffffff']})  # -> [(0, ['mono', 'navy']), (1, ['warm']), (2, ['pale'])]") == "[(0, ['mono', 'navy']), (1, ['warm']), (2, ['pale'])]"

def test_call_6():
    assert _run("edge_gray_bands({'pale': ['#ffffff'], 'mono': ['#000000'], 'warm': ['#ff0000']}, width=1.0)  # -> [(0, ['mono', 'warm', 'pale'])]") == "[(0, ['mono', 'warm', 'pale'])]"

def test_call_7():
    assert _run('edge_gray_bands({})  # -> []') == '[]'

def test_call_8():
    assert _run("linecolor_basis(dict(g=['a','b'], v=[1,2], h=['a','b']), 'g', 'v', hue='h', color='red')  # -> 'hue'") == "'hue'"

def test_call_9():
    assert _run("linecolor_basis(dict(g=['a','b'], v=[1,2]), 'g', 'v', color='red')  # -> 'color'") == "'color'"

def test_call_10():
    assert _run("linecolor_basis(dict(g=['a','b'], v=[1,2]), 'g', 'v', linecolor=None)  # -> 'cycle'") == "'cycle'"

def test_call_11():
    assert _run("linecolor_basis(dict(g=['a','b'], v=[1,2], h=['a','b']), 'g', 'v', hue='h', linecolor='gray')  # -> 'hue'") == "'hue'"

def test_call_12():
    assert _run("linecolor_basis(dict(g=['a','b'], v=[1,2]), 'g', 'v', linecolor=(0.1, 0.2, 0.3))  # -> 'explicit'") == "'explicit'"
