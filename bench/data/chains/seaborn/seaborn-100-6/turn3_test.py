import importlib

_mod = importlib.import_module('seaborn._marks.bar_inspection')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'import numpy as np\nimport pandas as pd\nimport matplotlib as mpl\nfrom seaborn._marks.bar import Bar\nfrom seaborn._core.scales import Continuous\nfrom seaborn._core.properties import Coordinate\nfrom seaborn._marks.color_resolution import bar_patch_colors, dot_stroke_colors\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run('bar_rectangles([0, 1, 2], [3, 0, -1.5]) == [(-0.4, 0.0, 0.8, 3.0), (1.6, 0.0, 0.8, -1.5)]') == 'True'

def test_call_1():
    assert _run("bar_rectangles([1, 2], [5, float('nan')], orient='y') == [(0.0, 0.6, 5.0, 0.8)]") == 'True'

def test_call_2():
    assert _run('bar_rectangles([10, 100], [2, 4], width=0.5, log=True) == [(5.6234, 0.0, 12.1594, 2.0), (56.2341, 0.0, 121.5938, 4.0)]') == 'True'

def test_call_3():
    assert _run('bar_rectangles([0, 1], [3, 1], baseline=1) == [(-0.4, 1.0, 0.8, 2.0)]') == 'True'

def test_call_4():
    assert _run('bar_rectangles([0, 1], [0, 0]) == []') == 'True'

def test_call_5():
    assert _run("patch_styles(['red', '#00ff00', 'C0'], [True, False, True], [1, 2, 0]) == [('#ff0000b2', '#ff0000ff', 1.0), ('#00ff0000', '#00ff00ff', 1.0)]") == 'True'

def test_call_6():
    assert _run("patch_styles(['#0000ff'], [True], [2], alpha=0.5) == [('#0000ff80', '#0000ffff', 1.0)]") == 'True'

def test_call_7():
    assert _run("patch_styles(['#ff000040'], [True], [1]) == [('#ff0000b2', '#ff0000ff', 1.0)]") == 'True'

def test_call_8():
    assert _run("patch_styles(['red'], [True], [float('nan')]) == []") == 'True'

def test_call_9():
    assert _run("face_agreement(['red', 'blue', 'green'], [True, False, True], [1, 1, 0]) == [(0, '#ff0000b2', '#ff0000b2'), (1, '#0000ff00', '#0000ffb2')]") == 'True'

def test_call_10():
    assert _run("face_agreement(['red', 'blue'], [True, True], [2, -1], marker='x') == [(0, '#ff0000b2', '#ff000000'), (1, '#0000ffb2', '#0000ff00')]") == 'True'

def test_call_11():
    assert _run("face_agreement(['#123456'], [False], [3], marker='s') == [(0, '#12345600', '#123456b2')]") == 'True'
