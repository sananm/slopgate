import importlib

_mod = importlib.import_module('seaborn._marks.legend_swatches')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'import numpy as np\nimport pandas as pd\nimport matplotlib as mpl\nfrom seaborn._marks.area import Area, Band\nfrom seaborn._core.scales import Nominal, Continuous\nfrom seaborn._core.properties import Color, Alpha\nfrom seaborn._core.rules import categorical_order\nfrom seaborn._marks.bar_inspection import face_agreement\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run('area_legend_swatches(["b", "a", "b"]) == [(\'b\', \'#1f77b433\', \'#1f77b4ff\', 1.0), (\'a\', \'#ff7f0e33\', \'#ff7f0eff\', 1.0)]') == 'True'

def test_call_1():
    assert _run('area_legend_swatches(["x", "y"], fill=False) == [(\'x\', \'#1f77b400\', \'#1f77b4ff\', 1.0), (\'y\', \'#ff7f0e00\', \'#ff7f0eff\', 1.0)]') == 'True'

def test_call_2():
    assert _run('area_legend_swatches(["p", "q", "r"], band=True) == [(\'p\', \'#1f77b433\', \'#1f77b4ff\', 0.0), (\'q\', \'#ff7f0e33\', \'#ff7f0eff\', 0.0), (\'r\', \'#2ca02c33\', \'#2ca02cff\', 0.0)]') == 'True'

def test_call_3():
    assert _run('legend_fill_agreement(["red", "C1", "#00ff00"], [True, False, True], [1.0, 0.0, 2.0]) == [(0, \'#ff0000b2\', \'#ff000033\'), (2, \'#00ff00b2\', \'#00ff0033\')]') == 'True'

def test_call_4():
    assert _run('legend_fill_agreement(["C1", "navy"], [False, True], [3.0, -1.0]) == [(0, \'#ff7f0e00\', \'#ff7f0e00\'), (1, \'#000080b2\', \'#00008033\')]') == 'True'

def test_call_5():
    assert _run('legend_fill_agreement(["red", "red"], [False, True], [1.0, 2.0]) == [(0, \'#ff000000\', \'#ff000000\'), (1, \'#ff0000b2\', \'#ff000033\')]') == 'True'

def test_call_6():
    assert _run('legend_fill_agreement(["red", "blue"], [True, True], [float("nan"), 0.0]) == []') == 'True'

def test_call_7():
    assert _run("alpha_legend_faces([0, 10], [10, 5, 2]) == [(10.0, '#1f77b4f2', '#1f77b4ff'), (5.0, '#1f77b49f', '#1f77b4ff'), (2.0, '#1f77b46e', '#1f77b4ff')]") == 'True'

def test_call_8():
    assert _run("alpha_legend_faces([4.0, 8.0, 6.0], [8.0, 7.0]) == [(8.0, '#1f77b4f2', '#1f77b4ff'), (7.0, '#1f77b4c9', '#1f77b4ff')]") == 'True'

def test_call_9():
    assert _run('alpha_legend_faces([1, 3], []) == []') == 'True'
