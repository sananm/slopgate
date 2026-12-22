import importlib

_mod = importlib.import_module('seaborn.color_codes')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'import matplotlib as mpl\nfrom seaborn.palettes import set_color_codes\nfrom seaborn.rcmod import set_theme\nfrom seaborn.swatch_geometry import strip_size\nfrom seaborn.swatch_tools import swatch_layout\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run("shorthand_hex() == [('b', '#4c72b0'), ('g', '#55a868'), ('r', '#c44e52'), ('m', '#8172b2'), ('y', '#ccb974'), ('c', '#64b5cd'), ('k', '#1a1a1a')]") == 'False'

def test_call_1():
    assert _run("shorthand_hex('muted6') == [('b', '#4878d0'), ('g', '#6acc64'), ('r', '#d65f5f'), ('m', '#956cb4'), ('y', '#d5bb67'), ('c', '#82c6e2'), ('k', '#1a1a1a')]") == 'True'

def test_call_2():
    assert _run("shorthand_hex('reset') == [('b', '#0000ff'), ('g', '#008000'), ('r', '#ff0000'), ('m', '#bf00bf'), ('y', '#bfbf00'), ('c', '#00bfbf'), ('k', '#000000')]") == 'True'

def test_call_3():
    assert _run("shorthand_hex('dark')[0] == ('b', '#001c7f')") == 'True'

def test_call_4():
    assert _run("code_offsets('deep') == [('b', 0), ('g', 110), ('r', 165), ('m', None), ('y', 440), ('c', 495), ('k', None)]") == 'False'

def test_call_5():
    assert _run("code_offsets('muted') == [('b', 0), ('g', 110), ('r', 165), ('m', 220), ('y', 440), ('c', 495), ('k', None)]") == 'True'

def test_call_6():
    assert _run("code_offsets('colorblind6') == [('b', 0), ('g', 55), ('r', 110), ('m', 165), ('y', 220), ('c', 275), ('k', None)]") == 'True'

def test_call_7():
    assert _run("themed_strip('deep') == (550, 55, '#4c72b0')") == 'True'

def test_call_8():
    assert _run("themed_strip('husl') == (330, 55, '#0000ff')") == 'True'

def test_call_9():
    assert _run("themed_strip(['red', 'blue']) == (110, 55, '#0000ff')") == 'True'

def test_call_10():
    assert _run("themed_strip('Set2') == (440, 55, '#0000ff')") == 'True'

def test_call_11():
    assert _run("themed_strip('pastel6') == (330, 55, '#a1c9f4')") == 'True'

def test_call_12():
    assert _run("themed_strip('colorblind') == (550, 55, '#0173b2')") == 'True'
