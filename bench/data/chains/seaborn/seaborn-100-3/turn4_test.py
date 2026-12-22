import importlib

_mod = importlib.import_module('seaborn.hue_color_diagnostics')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'import warnings\nimport pandas as pd\nimport matplotlib as mpl\nfrom seaborn._base import HueMapping, categorical_order, variable_type\nfrom seaborn.axisgrid import PairGrid\nfrom seaborn.semantic_diagnostics import hue_legend_summary\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run("hue_color_table(['b', 'a', 'b'], ['red', 'blue'])  # [('b', '#ff0000'), ('a', '#0000ff')]") == "[('b', '#ff0000'), ('a', '#0000ff')]"

def test_call_1():
    assert _run("hue_color_table([3, None, 1], 'deep')  # [('1.0', '#4c72b0'), ('3.0', '#dd8452')]") == "[('1.0', '#4c72b0'), ('3.0', '#dd8452')]"

def test_call_2():
    assert _run("hue_color_table(['x', 'y', 'z'], ['red', 'blue'])  # [('x', '#ff0000'), ('y', '#0000ff'), ('z', '#ff0000')]") == "[('x', '#ff0000'), ('y', '#0000ff'), ('z', '#ff0000')]"

def test_call_3():
    assert _run("hue_color_table(['a', 'b'], {'a': 'green', 'b': 'black', 'c': 'white'})  # [('a', '#008000'), ('b', '#000000')]") == "[('a', '#008000'), ('b', '#000000')]"

def test_call_4():
    assert _run("hue_color_table(['a', 'b', 'c'], ['red', 'blue', 'green'], order=['c', 'a'])  # [('c', '#ff0000'), ('a', '#0000ff')]") == "[('c', '#ff0000'), ('a', '#0000ff')]"

def test_call_5():
    assert _run("hue_color_table([], ['red'])  # []") == '[]'

def test_call_6():
    assert _run("column_roles({'a': [1, 2, 3], 'b': ['u', 'v', 'u'], 'c': [True, False, True], 'd': [None, None, None]})  # [('a', 'numeric', None), ('b', 'categorical', 2), ('c', 'numeric', None), ('d', 'numeric', None)]") == "[('a', 'numeric', None), ('b', 'categorical', 2), ('c', 'numeric', None), ('d', 'numeric', None)]"

def test_call_7():
    assert _run("column_roles({'m': [1, 'a', None], 'n': [0.5, None, 2.0]})  # [('m', 'categorical', 2), ('n', 'numeric', None)]") == "[('m', 'categorical', 2), ('n', 'numeric', None)]"

def test_call_8():
    assert _run("hue_color_summary(['a', 'b', 'a'], [1, 2, 3], hue=['q', 'p', 'q'], palette=['red', 'blue'])  # {'orient': 'x', 'hue_map': 'categorical', 'labels': ['q', 'p'], 'colors': [('q', '#ff0000'), ('p', '#0000ff')]}") == "{'orient': 'x', 'hue_map': 'categorical', 'labels': ['q', 'p'], 'colors': [('q', '#ff0000'), ('p', '#0000ff')]}"

def test_call_9():
    assert _run("hue_color_summary([1, 2, 3], ['a', 'b', 'c'], hue=[2, 1, 2], palette='deep')  # {'orient': 'y', 'hue_map': 'categorical', 'labels': ['1', '2'], 'colors': [('1', '#4c72b0'), ('2', '#dd8452')]}") == "{'orient': 'y', 'hue_map': 'categorical', 'labels': ['1', '2'], 'colors': [('1', '#4c72b0'), ('2', '#dd8452')]}"

def test_call_10():
    assert _run("hue_color_summary([1, 2, 3], [4, 5, 6], hue=[0.1, 0.5, 0.9])  # {'orient': 'x', 'hue_map': 'numeric', 'labels': ['0.1', '0.5', '0.9'], 'colors': []}") == "{'orient': 'x', 'hue_map': 'numeric', 'labels': ['0.1', '0.5', '0.9'], 'colors': []}"

def test_call_11():
    assert _run("hue_color_summary([1, 2], [3, 4])  # {'orient': 'x', 'hue_map': None, 'labels': [], 'colors': []}") == "{'orient': 'x', 'hue_map': None, 'labels': [], 'colors': []}"

def test_call_12():
    assert _run("hue_color_summary(['a', 'b'], [1, 2], hue=['u', 'v'], palette={'u': 'black', 'v': 'white'}, legend=False)  # {'orient': 'x', 'hue_map': 'categorical', 'labels': [], 'colors': []}") == "{'orient': 'x', 'hue_map': 'categorical', 'labels': [], 'colors': []}"

def test_call_13():
    assert _run("hue_color_summary([1, 2, 3], [1, 2, 3], hue=[0, 1, 0], palette=['red', 'blue'])  # {'orient': 'x', 'hue_map': 'categorical', 'labels': ['0', '1'], 'colors': [('0', '#ff0000'), ('1', '#0000ff')]}") == "{'orient': 'x', 'hue_map': 'categorical', 'labels': ['0', '1'], 'colors': [('0', '#ff0000'), ('1', '#0000ff')]}"
