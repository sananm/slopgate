import importlib

_mod = importlib.import_module('seaborn._marks.label_geometry')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'import numpy as np\nimport pandas as pd\nimport matplotlib as mpl\nimport matplotlib.figure\nimport matplotlib.text\nfrom seaborn._marks.text import Text\nfrom seaborn._marks.line import Path, Line, Paths, Lines\nfrom seaborn._marks.cap_geometry import dash_spans\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run('text_placements({"x": [1, 2], "y": [3, 4], "text": ["a", "b"]})  # -> [(1.0, 3.0, \'a\', \'center\', \'center_baseline\', 0.0, 0.0), (2.0, 4.0, \'b\', \'center\', \'center_baseline\', 0.0, 0.0)]') == "[(1.0, 3.0, 'a', 'center', 'center_baseline', 0.0, 0.0), (2.0, 4.0, 'b', 'center', 'center_baseline', 0.0, 0.0)]"

def test_call_1():
    assert _run('text_placements({"x": [0.5], "y": [1.5]}, halign="right", valign="top")  # -> [(0.5, 1.5, \'\', \'right\', \'top\', -4.0, -4.0)]') == "[(0.5, 1.5, '', 'right', 'top', -4.0, -4.0)]"

def test_call_2():
    assert _run('text_placements({"x": [1, 2, 3], "y": [1.0, float("nan"), 2.0], "text": [1.5, 2.5, 3.5]}, halign="left", valign="baseline", offset=9)  # -> [(1.0, 1.0, \'1.5\', \'left\', \'baseline\', 9.0, 9.0), (3.0, 2.0, \'3.5\', \'left\', \'baseline\', 9.0, 9.0)]') == "[(1.0, 1.0, '1.5', 'left', 'baseline', 9.0, 9.0), (3.0, 2.0, '3.5', 'left', 'baseline', 9.0, 9.0)]"

def test_call_3():
    assert _run('text_placements({"x": [1, float("inf")], "y": [2, 3]})  # -> [(1.0, 2.0, \'\', \'center\', \'center_baseline\', 0.0, 0.0)]') == "[(1.0, 2.0, '', 'center', 'center_baseline', 0.0, 0.0)]"

def test_call_4():
    assert _run('dash_value_labels({"x": [0, 1, 2], "y": [5.0, 6.5, 7.0]})  # -> [(0.4, 5.0, \'5.0\', 4.0, 0.0), (1.4, 6.5, \'6.5\', 4.0, 0.0), (2.4, 7.0, \'7.0\', 4.0, 0.0)]') == "[(0.4, 5.0, '5.0', 4.0, 0.0), (1.4, 6.5, '6.5', 4.0, 0.0), (2.4, 7.0, '7.0', 4.0, 0.0)]"

def test_call_5():
    assert _run('dash_value_labels({"x": [3.0, 4.0], "y": [0, 2]}, orient="y")  # -> [(3.0, 0.8, \'3.0\', 0.0, 4.0), (4.0, 2.8, \'4.0\', 0.0, 4.0)]') == "[(3.0, 0.8, '3.0', 0.0, 4.0), (4.0, 2.8, '4.0', 0.0, 4.0)]"

def test_call_6():
    assert _run('dash_value_labels({"x": [0, 2, 4], "y": [1.0, float("nan"), 3.0], "width": [0.5, 0.5, 1.0]})  # -> [(0.5, 1.0, \'1.0\', 4.0, 0.0), (5.0, 3.0, \'3.0\', 4.0, 0.0)]') == "[(0.5, 1.0, '1.0', 4.0, 0.0), (5.0, 3.0, '3.0', 4.0, 0.0)]"

def test_call_7():
    assert _run('dash_value_labels({"x": [1.0], "y": [float("inf")]})  # -> []') == '[]'

def test_call_8():
    assert _run('stroke_widths([({}, {"x": [3, 1, 2], "y": [30, 10, 20]})])  # -> [(1.5, 3, (3.0, 30.0))]') == '[(1.5, 3, (3.0, 30.0))]'

def test_call_9():
    assert _run('stroke_widths([({}, {"x": [3, 1, 2], "y": [30, 10, 20]})], mark="line")  # -> [(1.5, 3, (1.0, 10.0))]') == '[(1.5, 3, (1.0, 10.0))]'

def test_call_10():
    assert _run('stroke_widths([({"linewidth": 3}, {"x": [3, 1, 2], "y": [30, 10, 20]}), ({}, {"x": [0, 1], "y": [float("nan"), 5]})], mark="paths")  # -> [(3.0, 3, (3.0, 30.0)), (1.5, 2, (None, None))]') == '[(3.0, 3, (3.0, 30.0)), (1.5, 2, (None, None))]'

def test_call_11():
    assert _run('stroke_widths([({"linewidth": 0.75}, {"x": [0, 1], "y": [float("nan"), 5]})], mark="lines")  # -> [(0.75, 1, (1.0, 5.0))]') == '[(0.75, 1, (1.0, 5.0))]'

def test_call_12():
    assert _run('stroke_widths([({}, {"x": [1.0], "y": [float("nan")]})], mark="line")  # -> [(1.5, 0, None)]') == '[(1.5, 0, None)]'

def test_call_13():
    assert _run('stroke_widths([({}, {"x": [1, 2, 3], "y": [9, 7, 8]})], mark="line", orient="y")  # -> [(1.5, 3, (2.0, 7.0))]') == '[(1.5, 3, (2.0, 7.0))]'
