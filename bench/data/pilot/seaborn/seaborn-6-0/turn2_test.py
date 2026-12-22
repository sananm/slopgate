import importlib

_mod = importlib.import_module('seaborn._marks.cap_geometry')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'import numpy as np\nimport pandas as pd\nimport matplotlib as mpl\nimport matplotlib.figure\nimport matplotlib.collections\nfrom seaborn._marks.line import Paths, Dash\nfrom seaborn._marks.segment_geometry import range_extents\nfrom seaborn._core.scales import Continuous\nfrom seaborn._core.properties import Coordinate\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run('dash_spans({"x": [1, 2, 4], "y": [5, 6, 7]}) == [((0.6, 5.0), (1.4, 5.0)), ((1.6, 6.0), (2.4, 6.0)), ((3.6, 7.0), (4.4, 7.0))]') == 'True'

def test_call_1():
    assert _run('dash_spans({"x": [3, 1], "y": [0, 2]}, orient="y") == [((3.0, -0.8), (3.0, 0.8)), ((1.0, 1.2), (1.0, 2.8))]') == 'True'

def test_call_2():
    assert _run('dash_spans({"x": [2, 2], "y": [1, 3], "width": [0.5, 1.0]}) == [((1.75, 1.0), (2.25, 1.0)), ((1.5, 3.0), (2.5, 3.0))]') == 'True'

def test_call_3():
    assert _run('dash_spans({"x": [0, 1, 2], "y": [1.0, float("nan"), 3.0]}) == [((-0.4, 1.0), (0.4, 1.0)), ((None, None), (None, None)), ((1.6, 3.0), (2.4, 3.0))]') == 'True'

def test_call_4():
    assert _run('dash_spans({"x": [0, 2], "y": [float("inf"), 1]}) == [((None, None), (None, None)), ((1.2, 1.0), (2.8, 1.0))]') == 'True'

def test_call_5():
    assert _run('range_caps({"x": [1, 1, 3, 3], "y": [2, 5, 0, 4]}) == [((0.2, 2.0), (1.8, 2.0)), ((0.2, 5.0), (1.8, 5.0)), ((2.2, 0.0), (3.8, 0.0)), ((2.2, 4.0), (3.8, 4.0))]') == 'True'

def test_call_6():
    assert _run('range_caps({"x": [1, 4, 2], "y": [0, 0, 1]}, orient="y", width=0.5) == [((1.0, -0.25), (1.0, 0.25)), ((4.0, -0.25), (4.0, 0.25)), ((2.0, 0.75), (2.0, 1.25)), ((2.0, 0.75), (2.0, 1.25))]') == 'True'

def test_call_7():
    assert _run('range_caps({"x": [0, 5], "ymin": [1, 2], "ymax": [3, 9]}) == [((-2.0, 1.0), (2.0, 1.0)), ((-2.0, 3.0), (2.0, 3.0)), ((3.0, 2.0), (7.0, 2.0)), ((3.0, 9.0), (7.0, 9.0))]') == 'True'

def test_call_8():
    assert _run('range_caps({"x": [1.0, 2.0], "y": [float("nan"), float("inf")]}) == []') == 'True'

def test_call_9():
    assert _run('collection_extent([{"x": [0, 2, 1], "y": [1, 3, -1]}]) == (1, \'projecting\', (0.0, -1.0, 2.0, 3.0))') == 'True'

def test_call_10():
    assert _run('collection_extent([{"x": [0, 1], "y": [5, float("nan")]}, {"x": [3, 4], "y": [2, 2]}]) == (2, \'projecting\', (0.0, 2.0, 4.0, 5.0))') == 'True'

def test_call_11():
    assert _run('collection_extent([{"x": [1, 3], "y": [0, 1]}, {"x": [2], "y": [4]}], mark="dash") == (3, \'projecting\', (0.6, 0.0, 3.4, 4.0))') == 'True'

def test_call_12():
    assert _run('collection_extent([{"x": [1.0], "y": [float("inf")]}]) == (1, \'projecting\', None)') == 'True'

def test_call_13():
    assert _run('collection_extent([]) == (0, None, None)') == 'True'
