import importlib

_mod = importlib.import_module('seaborn.semantic_diagnostics')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'import warnings\nimport pandas as pd\nfrom seaborn._base import SizeMapping, VectorPlotter, infer_orient, variable_type\nfrom seaborn.legend_semantics import hue_legend_labels, hue_map_type\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run("orientation_report(x=['a', 'b', 'a'], y=[1.0, 2.0, 3.0])  # -> ('categorical', 'numeric', 'x')") == "('categorical', 'numeric', 'x')"

def test_call_1():
    assert _run("orientation_report(x=[1, 2, 3], y=['a', 'b', 'c'])  # -> ('numeric', 'categorical', 'y')") == "('numeric', 'categorical', 'y')"

def test_call_2():
    assert _run("orientation_report(x=[0, 1, 1], y=[2.5, 3.5, 4.5])  # -> ('numeric', 'numeric', 'x')") == "('numeric', 'numeric', 'x')"

def test_call_3():
    assert _run("orientation_report(y=['a', 'b'])  # -> (None, 'categorical', None)") == "(None, 'categorical', None)"

def test_call_4():
    assert _run("orientation_report(x=['a', 'b'], y=['c', 'd'], require_numeric=False)  # -> ('categorical', 'categorical', 'x')") == "('categorical', 'categorical', 'x')"

def test_call_5():
    assert _run("orientation_report(x=[1, 2], y=[3, 4], orient='h')  # -> ('numeric', 'numeric', 'y')") == "('numeric', 'numeric', 'y')"

def test_call_6():
    assert _run("size_levels(['b', 'a', 'b', 'c'])  # -> [('b', 2.0), ('a', 1.5), ('c', 1.0)]") == "[('b', 2.0), ('a', 1.5), ('c', 1.0)]"

def test_call_7():
    assert _run("size_levels([3, 1, 2], sizes=(10, 20))  # -> [('1', 20.0), ('2', 15.0), ('3', 10.0)]") == "[('1', 20.0), ('2', 15.0), ('3', 10.0)]"

def test_call_8():
    assert _run("size_levels(['x', 'y', 'z'], sizes=[5, 7])  # -> [('x', 5.0), ('y', 7.0), ('z', 5.0)]") == "[('x', 5.0), ('y', 7.0), ('z', 5.0)]"

def test_call_9():
    assert _run("size_levels(['a', None, 'b', 'c', 'd'])  # -> [('a', 2.0), ('b', 1.6667), ('c', 1.3333), ('d', 1.0)]") == "[('a', 2.0), ('b', 1.6667), ('c', 1.3333), ('d', 1.0)]"

def test_call_10():
    assert _run("size_levels(['a', 'a'])  # -> [('a', 1.0)]") == "[('a', 1.0)]"

def test_call_11():
    assert _run("hue_legend_summary(['a', 'b', 'c'], [1, 2, 3], ['u', 'v', 'u'])  # -> {'orient': 'x', 'hue_map': 'categorical', 'labels': ['u', 'v']}") == "{'orient': 'x', 'hue_map': 'categorical', 'labels': ['u', 'v']}"

def test_call_12():
    assert _run("hue_legend_summary([1, 2], [3, 4], [0, 1])  # -> {'orient': 'x', 'hue_map': 'categorical', 'labels': ['0', '1']}") == "{'orient': 'x', 'hue_map': 'categorical', 'labels': ['0', '1']}"

def test_call_13():
    assert _run("hue_legend_summary([1, 2, 3], ['a', 'b', 'c'], [0.5, 2.5, 1.5], legend=False)  # -> {'orient': 'y', 'hue_map': 'numeric', 'labels': []}") == "{'orient': 'y', 'hue_map': 'numeric', 'labels': []}"
