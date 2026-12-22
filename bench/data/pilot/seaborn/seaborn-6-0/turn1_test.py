import importlib

_mod = importlib.import_module('seaborn._marks.segment_geometry')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'import numpy as np\nimport pandas as pd\nimport matplotlib as mpl\nimport matplotlib.figure\nimport matplotlib.collections\nfrom seaborn._marks.line import Path, Paths, Range, Dash\nfrom seaborn._core.scales import Continuous\nfrom seaborn._core.properties import Coordinate\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run('trace_vertices({"x": [3, 1, 2], "y": [30, 10, 20]}, sort=False)  # [(3.0, 30.0), (1.0, 10.0), (2.0, 20.0)]') == '[(3.0, 30.0), (1.0, 10.0), (2.0, 20.0)]'

def test_call_1():
    assert _run('trace_vertices({"x": [1, 2, 3], "y": [1.0, float("nan"), 3.0]}, sort=False)  # [(1.0, 1.0), (None, None), (3.0, 3.0)]') == '[(1.0, 1.0), (None, None), (3.0, 3.0)]'

def test_call_2():
    assert _run('range_extents({"x": [2, 1, 2, 1], "y": [5, 3, 1, 7]})  # [(1.0, (3.0, 7.0)), (2.0, (1.0, 5.0))]') == '[(1.0, (3.0, 7.0)), (2.0, (1.0, 5.0))]'

def test_call_3():
    assert _run('range_extents({"x": [1, 1, 2], "ymin": [0, 2, 4], "ymax": [1, 3, 6]})  # [(1.0, (0.0, 2.0, 1.0, 3.0)), (2.0, (4.0, 6.0))]') == '[(1.0, (0.0, 2.0, 1.0, 3.0)), (2.0, (4.0, 6.0))]'

def test_call_4():
    assert _run('range_extents({"y": [1, 1, 2], "x": [4.0, float("nan"), 9.0]}, orient="y")  # [(1.0, (4.0, 4.0)), (2.0, (9.0, 9.0))]') == '[(1.0, (4.0, 4.0)), (2.0, (9.0, 9.0))]'

def test_call_5():
    assert _run('segment_bounds({"x": [1, 3], "y": [5, 2]}, mark="dash")  # (0.2, 2.0, 3.8, 5.0)') == '(0.2, 2.0, 3.8, 5.0)'

def test_call_6():
    assert _run('segment_bounds({"x": [2, 2], "y": [1, 4]}, mark="dash")  # (1.6, 1.0, 2.4, 4.0)') == '(1.6, 1.0, 2.4, 4.0)'

def test_call_7():
    assert _run('segment_bounds({"x": [1, 2], "y": [0, 4], "width": [0.5, 1.0]}, orient="y", mark="dash")  # (0.0, 0.0, 4.0, 4.0)') == '(1.0, -1.0, 2.0, 6.0)'

def test_call_8():
    assert _run('segment_bounds({"x": [1, 1, 4], "y": [2, 8, 5]}, mark="range")  # (1.0, 2.0, 4.0, 8.0)') == '(1.0, 2.0, 4.0, 8.0)'

def test_call_9():
    assert _run('segment_bounds({"x": [1.0], "y": [float("nan")]}, mark="paths")  # None') == 'None'
