import importlib

_mod = importlib.import_module('seaborn._marks.fill_geometry')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'import numpy as np\nimport pandas as pd\nimport matplotlib as mpl\nimport matplotlib.figure\nfrom seaborn._marks.area import Area, Band\nfrom seaborn._marks.base import resolve_properties\nfrom seaborn._marks.style_resolution import fill_patch_styles\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run('band_outline({"x": [2, 1, 2, 1], "y": [5, 3, 1, 4]})  # [(1.0, 3.0), (2.0, 1.0), (2.0, 5.0), (1.0, 4.0)]') == '[(1.0, 3.0), (2.0, 1.0), (2.0, 5.0), (1.0, 4.0)]'

def test_call_1():
    assert _run('band_outline({"x": [3, 1, 2], "ymin": [0, 1, 2], "ymax": [5, 6, 7]})  # [(1.0, 1.0), (2.0, 2.0), (3.0, 0.0), (3.0, 5.0), (2.0, 7.0), (1.0, 6.0)]') == '[(1.0, 1.0), (2.0, 2.0), (3.0, 0.0), (3.0, 5.0), (2.0, 7.0), (1.0, 6.0)]'

def test_call_2():
    assert _run('band_outline({"y": [2, 1, 2], "x": [0, 3, 4]}, orient="y")  # [(3.0, 1.0), (0.0, 2.0), (4.0, 2.0), (3.0, 1.0)]') == '[(3.0, 1.0), (0.0, 2.0), (4.0, 2.0), (3.0, 1.0)]'

def test_call_3():
    assert _run('band_outline({"x": [1, 2, 3], "y": [1, float("inf"), 2]})  # [(1.0, 1.0), (3.0, 2.0), (3.0, 2.0), (1.0, 1.0)]') == '[(1.0, 1.0), (3.0, 2.0), (3.0, 2.0), (1.0, 1.0)]'

def test_call_4():
    assert _run('band_outline({"x": [1.0], "y": [float("nan")]})  # []') == '[]'

def test_call_5():
    assert _run('area_outline({"x": [3, 1, 2], "y": [4, 5, 6]})  # [(1.0, 0.0), (2.0, 0.0), (3.0, 0.0), (3.0, 4.0), (2.0, 6.0), (1.0, 5.0)]') == '[(1.0, 0.0), (2.0, 0.0), (3.0, 0.0), (3.0, 4.0), (2.0, 6.0), (1.0, 5.0)]'

def test_call_6():
    assert _run('area_outline({"x": [1, 1, 0], "y": [2, 3, 4]})  # [(0.0, 0.0), (1.0, 0.0), (1.0, 0.0), (1.0, 3.0), (1.0, 2.0), (0.0, 4.0)]') == '[(0.0, 0.0), (1.0, 0.0), (1.0, 0.0), (1.0, 3.0), (1.0, 2.0), (0.0, 4.0)]'

def test_call_7():
    assert _run('area_outline({"x": [1, 2], "y": [3, 4], "baseline": [1, 2]})  # [(1.0, 1.0), (2.0, 2.0), (2.0, 4.0), (1.0, 3.0)]') == '[(1.0, 1.0), (2.0, 2.0), (2.0, 4.0), (1.0, 3.0)]'

def test_call_8():
    assert _run('area_outline({"x": [1, 2], "y": [3, 4], "baseline": [1, 1]}, baseline=-1)  # [(1.0, -1.0), (2.0, -1.0), (2.0, 4.0), (1.0, 3.0)]') == '[(1.0, -1.0), (2.0, -1.0), (2.0, 4.0), (1.0, 3.0)]'

def test_call_9():
    assert _run('area_outline({"y": [2, 1], "x": [5, 7]}, orient="y")  # [(0.0, 1.0), (0.0, 2.0), (5.0, 2.0), (7.0, 1.0)]') == '[(0.0, 1.0), (0.0, 2.0), (5.0, 2.0), (7.0, 1.0)]'

def test_call_10():
    assert _run('fill_sticky_edges([({}, {"x": [1, 2], "y": [3, 4]})])  # [((0.121569, 0.466667, 0.705882, 0.2), 2.0, (), (0.0, None))]') == '[((0.121569, 0.466667, 0.705882, 0.2), 2.0, (), (0.0, None))]'

def test_call_11():
    assert _run('fill_sticky_edges([({}, {"y": [1, 2], "x": [3, 4]})], orient="y")  # [((0.121569, 0.466667, 0.705882, 0.2), 2.0, (0.0, None), ())]') == '[((0.121569, 0.466667, 0.705882, 0.2), 2.0, (0.0, None), ())]'

def test_call_12():
    assert _run('fill_sticky_edges([({}, {"x": [1, 2], "ymin": [0, 1], "ymax": [2, 3]})], mark="band")  # [((0.121569, 0.466667, 0.705882, 0.2), 0.0, (), ())]') == '[((0.121569, 0.466667, 0.705882, 0.2), 0.0, (), ())]'

def test_call_13():
    assert _run('fill_sticky_edges([({}, {"x": [1.0], "y": [float("nan")]}), ({"fill": False}, {"x": [0, 1], "y": [1, 1]})])  # [((0.121569, 0.466667, 0.705882, 0.0), 2.0, (), (0.0, None))]') == '[((0.121569, 0.466667, 0.705882, 0.0), 2.0, (), (0.0, None))]'
