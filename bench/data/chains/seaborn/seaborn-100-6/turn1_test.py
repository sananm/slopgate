import importlib

_mod = importlib.import_module('seaborn._marks.dot_rendering')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'import numpy as np\nimport pandas as pd\nimport matplotlib as mpl\nimport matplotlib.figure\nfrom seaborn._marks.dot import Dot\nfrom seaborn._core.scales import Nominal, Continuous\nfrom seaborn._core.properties import Color, Marker, PointSize\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run("dot_facecolors(['a', 'b', 'a'], ['o', 'o', 'o'])  # -> ['#1f77b4ff', '#ff7f0eff', '#1f77b4ff']") == "['#1f77b4ff', '#ff7f0eff', '#1f77b4ff']"

def test_call_1():
    assert _run("dot_facecolors(['a', 'b'], ['o', 'x'])  # -> ['#1f77b4ff', '#ff7f0e00']") == "['#1f77b4ff', '#ff7f0e00']"

def test_call_2():
    assert _run("dot_facecolors(['b', 'a'], ['+', 's'])  # -> ['#1f77b400', '#ff7f0eff']") == "['#1f77b400', '#ff7f0eff']"

def test_call_3():
    assert _run("dot_facecolors(['a', 'b', 'c'], ['o', 'X', '1'])  # -> ['#1f77b4ff', '#ff7f0eff', '#2ca02c00']") == "['#1f77b4ff', '#ff7f0eff', '#2ca02c00']"

def test_call_4():
    assert _run("dot_facecolors(['z'], ['x'])  # -> ['#1f77b400']") == "['#1f77b400']"

def test_call_5():
    assert _run('dot_areas([1, 2, 3])  # -> [(4.0, 0.5), (34.0, 0.5), (64.0, 0.5)]') == '[(4.0, 0.5), (34.0, 0.5), (64.0, 0.5)]'

def test_call_6():
    assert _run("dot_areas([10, 0], marker='x')  # -> [(64.0, 0.75), (4.0, 0.75)]") == '[(64.0, 0.75), (4.0, 0.75)]'

def test_call_7():
    assert _run('dot_areas([0, 1, 4])  # -> [(4.0, 0.5), (19.0, 0.5), (64.0, 0.5)]') == '[(4.0, 0.5), (19.0, 0.5), (64.0, 0.5)]'

def test_call_8():
    assert _run("dot_areas([2, 6], marker='s')  # -> [(4.0, 0.5), (64.0, 0.5)]") == '[(4.0, 0.5), (64.0, 0.5)]'

def test_call_9():
    assert _run("draw_dot_groups(['g1', 'g1', 'g2'], ['a', 'b', 'a'])  # -> [('g1', 2, 2), ('g2', 1, 1)]") == "[('g1', 2, 2), ('g2', 1, 1)]"

def test_call_10():
    assert _run("draw_dot_groups(['b', 'a', 'b', 'b'], ['p', 'p', 'q', 'r'])  # -> [('b', 3, 3), ('a', 1, 1)]") == "[('b', 3, 3), ('a', 1, 1)]"

def test_call_11():
    assert _run("draw_dot_groups(['only', 'only', 'only'], ['s', 's', 's'])  # -> [('only', 3, 1)]") == "[('only', 3, 1)]"
