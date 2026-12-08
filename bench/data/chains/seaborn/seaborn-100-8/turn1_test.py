import importlib

_mod = importlib.import_module('seaborn.swatch_tools')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'import re\nimport numpy as np\nfrom seaborn.palettes import MPL_QUAL_PALS, color_palette, mpl_palette\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run('sample_positions("viridis", 3)  # -> [0.25, 0.5, 0.75]') == '[0.25, 0.5, 0.75]'

def test_call_1():
    assert _run('sample_positions("Blues", 4)  # -> [0.2, 0.4, 0.6, 0.8]') == '[0.2, 0.4, 0.6, 0.8]'

def test_call_2():
    assert _run('sample_positions("Set1", 3)  # -> [0.0, 0.125, 0.25]') == '[0.0, 0.125, 0.25]'

def test_call_3():
    assert _run('sample_positions("Set1", 12)  # -> [0.0, 0.125, 0.25, 0.375, 0.5, 0.625, 0.75, 0.875, 1.0]') == '[0.0, 0.125, 0.25, 0.375, 0.5, 0.625, 0.75, 0.875, 1.0]'

def test_call_4():
    assert _run('sample_positions("tab10", 2)  # -> [0.0, 0.1111]') == '[0.0, 0.1111]'

def test_call_5():
    assert _run('sample_positions("Set1_d", 2)  # -> [0.3333, 0.6667]') == '[0.3333, 0.6667]'

def test_call_6():
    assert _run('sample_positions("viridis", 0)  # -> []') == '[]'

def test_call_7():
    assert _run('swatch_layout("deep", 3)  # -> [(0, \'#4c72b0\'), (55, \'#dd8452\'), (110, \'#55a868\')]') == "[(0, '#4c72b0'), (55, '#dd8452'), (110, '#55a868')]"

def test_call_8():
    assert _run('swatch_layout(["red", "blue"], 3)  # -> [(0, \'#ff0000\'), (55, \'#0000ff\'), (110, \'#ff0000\')]') == "[(0, '#ff0000'), (55, '#0000ff'), (110, '#ff0000')]"

def test_call_9():
    assert _run('swatch_layout("blend:#000000,#ffffff", 3)  # -> [(0, \'#000000\'), (55, \'#808080\'), (110, \'#ffffff\')]') == "[(0, '#000000'), (55, '#808080'), (110, '#ffffff')]"

def test_call_10():
    assert _run('swatch_layout("Set1", 2)  # -> [(0, \'#e41a1c\'), (55, \'#377eb8\')]') == "[(0, '#e41a1c'), (55, '#377eb8')]"

def test_call_11():
    assert _run('swatch_layout([])  # -> []') == '[]'

def test_call_12():
    assert _run('palette_from_swatches(\'<svg  width="110" height="55"><rect x="55" y="0" width="55" height="55" style="fill:#0000ff;stroke-width:2;stroke:rgb(255,255,255)"/><rect x="0" y="0" width="55" height="55" style="fill:#ff0000;stroke-width:2;stroke:rgb(255,255,255)"/></svg>\')  # -> [(255, 0, 0), (0, 0, 255)]') == '[(255, 0, 0), (0, 0, 255)]'

def test_call_13():
    assert _run('palette_from_swatches(\'<svg  width="0" height="55"></svg>\')  # -> []') == '[]'
