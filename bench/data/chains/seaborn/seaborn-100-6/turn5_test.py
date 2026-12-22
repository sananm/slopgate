import importlib

_mod = importlib.import_module('seaborn._marks.alpha_swatches')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'import numpy as np\nimport pandas as pd\nimport matplotlib as mpl\nfrom seaborn._marks.area import Area, Band\nfrom seaborn._marks.bar import Bar\nfrom seaborn._core.scales import Continuous\nfrom seaborn._core.properties import Alpha\nfrom seaborn._marks.legend_swatches import alpha_legend_faces\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run("bar_alpha_swatches([0, 10], [0, 5, 10]) == [(0.0, '#1f77b44c', '#1f77b4ff'), (5.0, '#1f77b49f', '#1f77b4ff'), (10.0, '#1f77b4f2', '#1f77b4ff')]") == 'True'

def test_call_1():
    assert _run("bar_alpha_swatches([0, 10], [10, 0], fill=False) == [(10.0, '#1f77b400', '#1f77b4ff'), (0.0, '#1f77b400', '#1f77b4ff')]") == 'True'

def test_call_2():
    assert _run("bar_alpha_swatches([0, 10], [0, 10], color='#ff000080') == [(0.0, '#ff000080', '#ff000080'), (10.0, '#ff000080', '#ff000080')]") == 'True'

def test_call_3():
    assert _run("bar_alpha_swatches([2, 4], [3], color='red') == [(3.0, '#ff00009f', '#ff0000ff')]") == 'True'

def test_call_4():
    assert _run('bar_alpha_swatches([0, 10], []) == []') == 'True'

def test_call_5():
    assert _run("legend_face_pairs([0, 10], [0, 5, 10]) == [(0.0, '#1f77b44c', '#1f77b44c'), (5.0, '#1f77b49f', '#1f77b49f'), (10.0, '#1f77b4f2', '#1f77b4f2')]") == 'True'

def test_call_6():
    assert _run("legend_face_pairs([0, 10], [5], fill=False) == [(5.0, '#1f77b49f', '#1f77b400')]") == 'True'

def test_call_7():
    assert _run('legend_face_pairs([0, 10], []) == []') == 'True'

def test_call_8():
    assert _run('area_outline([2, 0, 1], [3, 1, 2]) == [(0.0, 0.0), (1.0, 0.0), (2.0, 0.0), (2.0, 3.0), (1.0, 2.0), (0.0, 1.0)]') == 'True'

def test_call_9():
    assert _run("area_outline([0, 1], [1, 2], orient='y') == [(0.0, 0.0), (0.0, 1.0), (2.0, 1.0), (1.0, 0.0)]") == 'True'

def test_call_10():
    assert _run('area_outline([1, 1, 0], [2, 3, 1], baseline=0.5) == [(0.0, 0.5), (1.0, 0.5), (1.0, 0.5), (1.0, 3.0), (1.0, 2.0), (0.0, 1.0)]') == 'True'

def test_call_11():
    assert _run('area_outline([1, 0, 1, 0], [5, 2, 3, 4], band=True) == [(0.0, 2.0), (1.0, 3.0), (1.0, 5.0), (0.0, 4.0)]') == 'True'

def test_call_12():
    assert _run("area_outline([0, 1, 0], [1, 3, 2], orient='y', band=True) == [(1.0, 0.0), (3.0, 1.0), (3.0, 1.0), (2.0, 0.0)]") == 'True'
