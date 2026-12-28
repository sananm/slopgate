import importlib

_mod = importlib.import_module('seaborn.hue_resolution')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'from types import SimpleNamespace\nimport numpy as np\nimport pandas as pd\nimport matplotlib as mpl\nfrom seaborn._base import HueMapping, SizeMapping, variable_type\nfrom seaborn.utils import remove_na\nfrom seaborn.dual_semantics import scale_offsets\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run("hue_scale_kind([1, 2, 3]) == ('numeric', 1.0, 3.0)") == 'True'

def test_call_1():
    assert _run("hue_scale_kind([1, 2, 3], norm=(0, 10)) == ('numeric', 0.0, 10.0)") == 'True'

def test_call_2():
    assert _run("hue_scale_kind([1, 2, 3], palette='deep', norm=(0, 5)) == ('categorical', None, None)") == 'True'

def test_call_3():
    assert _run("hue_scale_kind([1, 2, 3], palette={1: 'r', 2: 'g', 3: 'b'}, norm=(0, 5)) == ('numeric', None, None)") == 'True'

def test_call_4():
    assert _run("hue_scale_kind([1, 2, 3], input_format='wide') == ('categorical', None, None)") == 'True'

def test_call_5():
    assert _run("hue_scale_kind([None, float('nan')]) is None") == 'True'

def test_call_6():
    assert _run("query_swatch_report([0, 1, 2, 3, 4], [2, 5, None, -1], palette='blend:#000000,#ffffff') == [(2, '#808080', 1.5, 0.0), (5, '#ffffff', 2.0, 0.25), (-1, '#000000', 1.0, -0.25)]") == 'True'

def test_call_7():
    assert _run("query_swatch_report([0, 1, 2, 3, 4], [1, 3], palette='blend:#000000,#ffffff', size_norm=(0, 2)) == [(1, '#404040', 1.5, -0.25), (3, '#c0c0c0', 2.0, -0.25)]") == 'True'

def test_call_8():
    assert _run("query_swatch_report([0, 1, 2, 3, 4], [1], palette='blend:#000000,#ffffff', sizes=(2, 10)) == [(1, '#404040', 4.0, 0.0)]") == 'True'

def test_call_9():
    assert _run("query_swatch_report([0, 1, 2], [1], palette='deep') == []") == 'True'

def test_call_10():
    assert _run("hue_lookup_sources([0, 1, 2, 3, 4], [2, 2.5, 5, None, -1]) == [(2, 'level'), (2.5, 'interpolated'), (5, 'clipped'), (-1, 'clipped')]") == 'True'

def test_call_11():
    assert _run("hue_lookup_sources(['a', 'b'], ['b', 'c']) == [('b', 'level'), ('c', 'blank')]") == 'True'

def test_call_12():
    assert _run("hue_lookup_sources([0, 4], [2.0, 4], norm=(0, 2)) == [(2.0, 'interpolated'), (4, 'level')]") == 'True'

def test_call_13():
    assert _run("hue_lookup_sources([0, 1, 2], [1, 5], palette='deep') == [(1, 'level'), (5, 'blank')]") == 'True'
