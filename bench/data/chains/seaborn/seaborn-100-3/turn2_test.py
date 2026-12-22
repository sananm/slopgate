import importlib

_mod = importlib.import_module('seaborn.legend_semantics')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'import pandas as pd\nimport matplotlib as mpl\nfrom matplotlib.figure import Figure\nfrom seaborn._base import HueMapping, VectorPlotter, categorical_order, variable_type\nfrom seaborn.legend_inspection import numeric_legend_entries\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run("hue_map_type([1, 2, 3])  # -> 'numeric'") == "'numeric'"

def test_call_1():
    assert _run("hue_map_type([0, 1, 1])  # -> 'categorical'") == "'categorical'"

def test_call_2():
    assert _run('hue_map_type([1, 2, 3], palette="deep")  # -> \'categorical\'') == "'categorical'"

def test_call_3():
    assert _run('hue_map_type(["a", "b"], norm=(0, 10))  # -> \'numeric\'') == "'numeric'"

def test_call_4():
    assert _run('hue_map_type([1.5, 2.5], input_format="wide")  # -> \'categorical\'') == "'categorical'"

def test_call_5():
    assert _run('hue_legend_labels(["b", "a", "b", None])  # -> [\'b\', \'a\']') == "['b', 'a']"

def test_call_6():
    assert _run('hue_legend_labels([3, 1, 2], palette="deep")  # -> [\'1\', \'2\', \'3\']') == "['1', '2', '3']"

def test_call_7():
    assert _run("hue_legend_labels(range(13))  # -> ['0', '2', '4', '6', '8', '10', '12']") == "['0', '2', '4', '6', '8', '10', '12']"

def test_call_8():
    assert _run('hue_legend_labels([2.5, 1.0, 2.5], verbosity=False)  # -> []') == '[]'

def test_call_9():
    assert _run('hue_legend_labels([])  # -> []') == '[]'

def test_call_10():
    assert _run('semantic_legend_rows({"x": [1, 2, 3], "y": [4, 5, 6], "g": ["b", "a", "b"]}, "x", "y", hue="g")  # -> (\'g\', [\'b\', \'a\'])') == "('g', ['b', 'a'])"

def test_call_11():
    assert _run('semantic_legend_rows({"x": [1, 2, 3], "y": [4, 5, 6], "g": ["b", "a", "b"]}, "x", "y", hue="g", size="x")  # -> (\'\', [\'g\', \'b\', \'a\', \'x\', \'1\', \'2\', \'3\'])') == "('', ['g', 'b', 'a', 'x', '1', '2', '3'])"

def test_call_12():
    assert _run('semantic_legend_rows({"x": [1, 2, 3], "y": [4, 5, 6], "g": ["b", "a", "b"]}, "x", "y", hue="g", size="g")  # -> (\'g\', [\'b\', \'a\'])') == "('g', ['b', 'a'])"

def test_call_13():
    assert _run('semantic_legend_rows({"x": list(range(13)), "y": list(range(13))}, "x", "y", size="x", legend=False)  # -> None') == 'None'
