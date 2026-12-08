import importlib

_mod = importlib.import_module('seaborn.theme_report')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'import matplotlib as mpl\nfrom seaborn import rcmod\nfrom seaborn.cycle_probe import styled_context\nfrom seaborn.rcmod import axes_style, plotting_context\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run('style_diff("white", "ticks")  # -> [(\'xtick.bottom\', False, True), (\'ytick.left\', False, True)]') == "[('xtick.bottom', False, True), ('ytick.left', False, True)]"

def test_call_1():
    assert _run('style_diff("darkgrid", "whitegrid")  # -> [(\'axes.facecolor\', \'#EAEAF2\', \'white\'), (\'axes.edgecolor\', \'white\', \'.8\'), (\'grid.color\', \'white\', \'.8\')]') == "[('axes.facecolor', '#EAEAF2', 'white'), ('axes.edgecolor', 'white', '.8'), ('grid.color', 'white', '.8')]"

def test_call_2():
    assert _run('style_diff("whitegrid", "ticks")  # -> [(\'axes.grid\', True, False), (\'axes.edgecolor\', \'.8\', \'.15\'), (\'xtick.bottom\', False, True), (\'ytick.left\', False, True)]') == "[('axes.grid', True, False), ('axes.edgecolor', '.8', '.15'), ('xtick.bottom', False, True), ('ytick.left', False, True)]"

def test_call_3():
    assert _run('style_diff("white", "white", rc={"axes.grid": True, "font.size": 20})  # -> [(\'axes.grid\', True, False)]') == "[('axes.grid', True, False)]"

def test_call_4():
    assert _run('style_diff("white", "ticks", rc={"xtick.bottom": True})  # -> [(\'ytick.left\', False, True)]') == "[('ytick.left', False, True)]"

def test_call_5():
    assert _run('font_sizes("paper")  # -> [(\'font.size\', 9.6), (\'axes.labelsize\', 9.6), (\'axes.titlesize\', 9.6), (\'xtick.labelsize\', 8.8), (\'ytick.labelsize\', 8.8), (\'legend.fontsize\', 8.8), (\'legend.title_fontsize\', 9.6)]') == "[('font.size', 9.6), ('axes.labelsize', 9.6), ('axes.titlesize', 9.6), ('xtick.labelsize', 8.8), ('ytick.labelsize', 8.8), ('legend.fontsize', 8.8), ('legend.title_fontsize', 9.6)]"

def test_call_6():
    assert _run('font_sizes("talk", font_scale=0.5)  # -> [(\'font.size\', 9.0), (\'axes.labelsize\', 9.0), (\'axes.titlesize\', 9.0), (\'xtick.labelsize\', 8.25), (\'ytick.labelsize\', 8.25), (\'legend.fontsize\', 8.25), (\'legend.title_fontsize\', 9.0)]') == "[('font.size', 9.0), ('axes.labelsize', 9.0), ('axes.titlesize', 9.0), ('xtick.labelsize', 8.25), ('ytick.labelsize', 8.25), ('legend.fontsize', 8.25), ('legend.title_fontsize', 9.0)]"

def test_call_7():
    assert _run('font_sizes("poster", rc={"font.size": 30, "axes.linewidth": 5, "bogus.key": 1})  # -> [(\'font.size\', 30.0), (\'axes.labelsize\', 24.0), (\'axes.titlesize\', 24.0), (\'xtick.labelsize\', 22.0), (\'ytick.labelsize\', 22.0), (\'legend.fontsize\', 22.0), (\'legend.title_fontsize\', 24.0)]') == "[('font.size', 30.0), ('axes.labelsize', 24.0), ('axes.titlesize', 24.0), ('xtick.labelsize', 22.0), ('ytick.labelsize', 22.0), ('legend.fontsize', 22.0), ('legend.title_fontsize', 24.0)]"

def test_call_8():
    assert _run('font_sizes({"font.size": 10})  # -> []') == '[]'

def test_call_9():
    assert _run('themed_probe("darkgrid", "deep")  # -> (\'#eaeaf2\', 10, \'#4c72b0\', 12.0)') == "('#eaeaf2', 10, '#4c72b0', 12.0)"

def test_call_10():
    assert _run('themed_probe("white", "husl", context="talk")  # -> (\'#ffffff\', 6, \'#0000ff\', 18.0)') == "('#ffffff', 6, '#0000ff', 18.0)"

def test_call_11():
    assert _run('themed_probe("ticks", "dark", context="paper", font_scale=2)  # -> (\'#ffffff\', 10, \'#001c7f\', 19.2)') == "('#ffffff', 10, '#001c7f', 19.2)"

def test_call_12():
    assert _run('themed_probe("dark", "deep6")  # -> (\'#eaeaf2\', 6, \'#4c72b0\', 12.0)') == "('#eaeaf2', 6, '#4c72b0', 12.0)"

def test_call_13():
    assert _run('themed_probe("whitegrid", ["#ff0000", "#00ff00"])  # -> (\'#ffffff\', 2, \'#0000ff\', 12.0)') == "('#ffffff', 2, '#0000ff', 12.0)"
