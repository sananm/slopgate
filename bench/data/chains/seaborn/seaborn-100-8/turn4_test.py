import importlib

_mod = importlib.import_module('seaborn.cycle_probe')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'import matplotlib as mpl\nfrom seaborn.color_codes import shorthand_hex\nfrom seaborn.palettes import color_palette\nfrom seaborn.rcmod import set_palette, set_style\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run("cycle_hex('deep6')  # ['#4c72b0', '#55a868', '#c44e52', '#8172b2', '#ccb974', '#64b5cd']") == "['#4c72b0', '#55a868', '#c44e52', '#8172b3', '#ccb974', '#64b5cd']"

def test_call_1():
    assert _run("cycle_hex('deep', 12)  # ['#4c72b0', '#dd8452', '#55a868', '#c44e52', '#8172b3', '#937860', '#da8bc3', '#8c8c8c', '#ccb974', '#64b5cd', '#4c72b0', '#dd8452']") == "['#4c72b0', '#dd8452', '#55a868', '#c44e52', '#8172b3', '#937860', '#da8bc3', '#8c8c8c', '#ccb974', '#64b5cd', '#4c72b0', '#dd8452']"

def test_call_2():
    assert _run("cycle_hex(['red', 'blue'], 3)  # ['#ff0000', '#0000ff', '#ff0000']") == "['#ff0000', '#0000ff', '#ff0000']"

def test_call_3():
    assert _run("cycle_hex('Set2')  # ['#66c2a5', '#fc8d62', '#8da0cb', '#e78ac3', '#a6d854', '#ffd92f']") == "['#66c2a5', '#fc8d62', '#8da0cb', '#e78ac3', '#a6d854', '#ffd92f', '#e5c494', '#b3b3b3']"

def test_call_4():
    assert _run("len(cycle_hex('husl'))  # 6") == '6'

def test_call_5():
    assert _run("remapped_codes('deep')  # [('b', '#4c72b0'), ('g', '#55a868'), ('r', '#c44e52'), ('m', '#8172b2'), ('y', '#ccb974'), ('c', '#64b5cd'), ('k', '#1a1a1a')]") == "[('b', '#4c72b0'), ('g', '#55a868'), ('r', '#c44e52'), ('m', '#8172b3'), ('y', '#ccb974'), ('c', '#64b5cd'), ('k', '#1a1a1a')]"

def test_call_6():
    assert _run("remapped_codes('muted6')  # [('b', '#4878d0'), ('g', '#6acc64'), ('r', '#d65f5f'), ('m', '#956cb4'), ('y', '#d5bb67'), ('c', '#82c6e2'), ('k', '#1a1a1a')]") == "[('b', '#4878d0'), ('g', '#6acc64'), ('r', '#d65f5f'), ('m', '#956cb4'), ('y', '#d5bb67'), ('c', '#82c6e2'), ('k', '#1a1a1a')]"

def test_call_7():
    assert _run("remapped_codes('husl')  # []") == '[]'

def test_call_8():
    assert _run("remapped_codes('Set2')  # []") == '[]'

def test_call_9():
    assert _run("remapped_codes(['red', 'blue'])  # []") == '[]'

def test_call_10():
    assert _run("styled_context('darkgrid', 'deep')  # ('#eaeaf2', 10, '#0000ff')") == "('#eaeaf2', 10, '#0000ff')"

def test_call_11():
    assert _run("styled_context('ticks', 'husl')  # ('#ffffff', 6, '#0000ff')") == "('#ffffff', 6, '#0000ff')"

def test_call_12():
    assert _run("styled_context('whitegrid', ['red'])  # ('#ffffff', 1, '#0000ff')") == "('#ffffff', 1, '#0000ff')"
