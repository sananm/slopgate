import importlib

_mod = importlib.import_module('seaborn._marks.color_resolution')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'import numpy as np\nimport pandas as pd\nimport matplotlib as mpl\nfrom seaborn._marks.bar import Bar\nfrom seaborn._marks.dot import Dot\nfrom seaborn._marks.base import resolve_color\nfrom seaborn._marks.dot_rendering import dot_facecolors\nfrom seaborn._core.scales import Nominal\nfrom seaborn._core.properties import Color\nfrom seaborn._core.rules import categorical_order\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run("bar_patch_colors(['red', 'blue'], [True, True], 0.5)  # [('#ff000080', '#ff0000ff'), ('#0000ff80', '#0000ffff')]") == "[('#ff000080', '#ff0000ff'), ('#0000ff80', '#0000ffff')]"

def test_call_1():
    assert _run("bar_patch_colors(['#00ff0040', 'black'], [True, False])  # [('#00ff00b2', '#00ff00ff'), ('#00000000', '#000000ff')]") == "[('#00ff00b2', '#00ff00ff'), ('#00000000', '#000000ff')]"

def test_call_2():
    assert _run("bar_patch_colors(['red'], [False], 1.0)  # [('#ff000000', '#ff0000ff')]") == "[('#ff000000', '#ff0000ff')]"

def test_call_3():
    assert _run("dot_stroke_colors(['red'], 'o')  # [('#ff0000ff', '#000000ff', 0.5)]") == "[('#ff0000ff', '#000000ff', 0.5)]"

def test_call_4():
    assert _run("dot_stroke_colors(['red', 'blue'], 'x')  # [('#ff000000', '#ff0000ff', 0.75), ('#0000ff00', '#0000ffff', 0.75)]") == "[('#ff000000', '#ff0000ff', 0.75), ('#0000ff00', '#0000ffff', 0.75)]"

def test_call_5():
    assert _run("dot_stroke_colors(['red'], 'o', alpha=0.5)  # [('#ff000080', '#00000080', 0.5)]") == "[('#ff000080', '#00000080', 0.5)]"

def test_call_6():
    assert _run("dot_stroke_colors(['red'], 'o', edgecolor='#0000ff40', alpha=0.5)  # [('#ff000080', '#0000ff40', 0.5)]") == "[('#ff000080', '#0000ff40', 0.5)]"

def test_call_7():
    assert _run("dot_stroke_colors(['#ff000040'], 's')  # [('#ff0000ff', '#000000ff', 0.5)]") == "[('#ff0000ff', '#000000ff', 0.5)]"

def test_call_8():
    assert _run("dot_stroke_colors(['blue'], '+', edgecolor='red', alpha=0.5)  # [('#0000ff00', '#0000ff80', 0.75)]") == "[('#0000ff00', '#0000ff80', 0.75)]"

def test_call_9():
    assert _run("swatch_table(['a', 'b', 'a'], ['o', 'x', 'x'])  # [('a', '#1f77b4ff', '#1f77b4b2'), ('b', '#ff7f0e00', '#ff7f0eb2')]") == "[('a', '#1f77b4ff', '#1f77b4b2'), ('b', '#ff7f0e00', '#ff7f0eb2')]"

def test_call_10():
    assert _run("swatch_table(['z', 'y'], ['+', 's'])  # [('z', '#1f77b400', '#1f77b4b2'), ('y', '#ff7f0eff', '#ff7f0eb2')]") == "[('z', '#1f77b400', '#1f77b4b2'), ('y', '#ff7f0eff', '#ff7f0eb2')]"

def test_call_11():
    assert _run("swatch_table(['q'], ['o'])  # [('q', '#1f77b4ff', '#1f77b4b2')]") == "[('q', '#1f77b4ff', '#1f77b4b2')]"
