import importlib

_mod = importlib.import_module('seaborn.swatch_geometry')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'import re\nfrom seaborn.palettes import color_palette, light_palette\nfrom seaborn.swatch_tools import swatch_layout\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run("swatch_at(['red', 'blue'], 0)  # -> '#ff0000'") == "'#ff0000'"

def test_call_1():
    assert _run("swatch_at(['red', 'blue'], 54)  # -> '#ff0000'") == "'#ff0000'"

def test_call_2():
    assert _run("swatch_at(['red', 'blue'], 55)  # -> '#0000ff'") == "'#0000ff'"

def test_call_3():
    assert _run("swatch_at(['red', 'blue'], 110)  # -> None") == 'None'

def test_call_4():
    assert _run("swatch_at(['red', 'blue'], 115, n_colors=3)  # -> '#ff0000'") == "'#ff0000'"

def test_call_5():
    assert _run("swatch_at('deep', 60)  # -> '#dd8452'") == "'#dd8452'"

def test_call_6():
    assert _run("strip_size('deep')  # -> (550, 55)") == '(550, 55)'

def test_call_7():
    assert _run("strip_size(['red', 'blue', 'green'], 2)  # -> (110, 55)") == '(110, 55)'

def test_call_8():
    assert _run('strip_size([])  # -> (0, 55)') == '(0, 55)'

def test_call_9():
    assert _run("anchor_offset('red')  # -> 275") == '275'

def test_call_10():
    assert _run("anchor_offset('red', reverse=True)  # -> 0") == '0'

def test_call_11():
    assert _run("anchor_offset('#0000ff', n_colors=3)  # -> 110") == '110'

def test_call_12():
    assert _run("anchor_offset('red', n_colors=1)  # -> None") == 'None'
