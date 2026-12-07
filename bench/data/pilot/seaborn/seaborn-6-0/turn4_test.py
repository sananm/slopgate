import importlib

_mod = importlib.import_module('seaborn._marks.style_resolution')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'import numpy as np\nimport pandas as pd\nimport matplotlib as mpl\nimport matplotlib.figure\nfrom seaborn._marks.base import resolve_properties, resolve_color\nfrom seaborn._marks.text import Text\nfrom seaborn._marks.line import Paths\nfrom seaborn._marks.area import Area, Band\nfrom seaborn._marks.label_geometry import text_placements\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run("text_label_styles({'x': [1, 2], 'y': [3, 4], 'text': ['a', 'b']}) == [('a', 'center', 'center_baseline', 0.0, 0.0, (0.0, 0.0, 0.0, 1.0), 10.0), ('b', 'center', 'center_baseline', 0.0, 0.0, (0.0, 0.0, 0.0, 1.0), 10.0)]") == 'True'

def test_call_1():
    assert _run("text_label_styles({'x': [1, float('inf')], 'y': [3, 4], 'text': ['a', 'b']}, halign='left', color='C1') == [('a', 'left', 'center_baseline', 4.0, 0.0, (1.0, 0.498039, 0.054902, 1.0), 10.0)]") == 'True'

def test_call_2():
    assert _run("text_label_styles({'x': [0], 'y': [0], 'text': [7]}, valign='top', offset=2, color=(1, 0, 0, 0.5), fontsize=14) == [('7', 'center', 'top', 0.0, -2.0, (1.0, 0.0, 0.0, 0.5), 14.0)]") == 'True'

def test_call_3():
    assert _run("text_label_styles({'x': [1.0], 'y': [2.0]}, valign='bottom') == [('', 'center', 'bottom', 0.0, 4.0, (0.0, 0.0, 0.0, 1.0), 10.0)]") == 'True'

def test_call_4():
    assert _run("text_label_styles({'x': [], 'y': []}) == []") == 'True'

def test_call_5():
    assert _run("path_stroke_styles([({}, {'x': [0, 1, 2], 'y': [1, 2, 3]})]) == [((0.121569, 0.466667, 0.705882, 1.0), 1.5, 3)]") == 'True'

def test_call_6():
    assert _run("path_stroke_styles([({'linewidth': 3}, {'x': [0, 1], 'y': [0, 1]}), ({'alpha': 0.5}, {'x': [0, 1, float('nan')], 'y': [1, 0, 2]})]) == [((0.121569, 0.466667, 0.705882, 1.0), 3.0, 2), ((0.121569, 0.466667, 0.705882, 0.5), 1.5, 3)]") == 'True'

def test_call_7():
    assert _run("path_stroke_styles([({'linewidth': 3}, {'x': [0, 1], 'y': [0, 1]})], linewidth=2, color='C1') == [((1.0, 0.498039, 0.054902, 1.0), 2.0, 2)]") == 'True'

def test_call_8():
    assert _run('path_stroke_styles([]) == []') == 'True'

def test_call_9():
    assert _run("fill_patch_styles([({}, {'x': [0, 0, 1, 1], 'y': [1, 3, 2, 5]})]) == [((0.121569, 0.466667, 0.705882, 0.2), (0.121569, 0.466667, 0.705882, 1.0), 0.0, 5)]") == 'True'

def test_call_10():
    assert _run("fill_patch_styles([({'fill': False}, {'x': [0, 1, 2], 'y': [1, 3, 2]})], mark='area') == [((0.121569, 0.466667, 0.705882, 0.0), (0.121569, 0.466667, 0.705882, 1.0), 2.0, 7)]") == 'True'

def test_call_11():
    assert _run("fill_patch_styles([({'alpha': 0.5}, {'x': [0, 1], 'ymin': [0, 1], 'ymax': [2, 1]}), ({}, {'x': [1.0, float('inf')], 'y': [1.0, 2.0]})]) == [((0.121569, 0.466667, 0.705882, 0.5), (0.121569, 0.466667, 0.705882, 1.0), 0.0, 5), ((0.121569, 0.466667, 0.705882, 0.2), (0.121569, 0.466667, 0.705882, 1.0), 0.0, 2)]") == 'True'

def test_call_12():
    assert _run("fill_patch_styles([({}, {'x': [2, 1], 'y': [0, 1]})], mark='area', orient='y') == [((0.121569, 0.466667, 0.705882, 0.2), (0.121569, 0.466667, 0.705882, 1.0), 2.0, 5)]") == 'True'

def test_call_13():
    assert _run("fill_patch_styles([({}, {'x': [float('nan')], 'y': [1.0]})]) == []") == 'True'
