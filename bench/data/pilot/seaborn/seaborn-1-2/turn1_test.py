import importlib

_mod = importlib.import_module('seaborn.external.docparams')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'from seaborn.external.docscrape import NumpyDocString, Reader\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run("param_types('x, y : vectors or keys\\n    Variables.\\nhue : key\\n    Grouping.')  # [('x', 'vectors or keys'), ('y', 'vectors or keys'), ('hue', 'key')]") == "[('x', 'vectors or keys'), ('y', 'vectors or keys'), ('hue', 'key')]"

def test_call_1():
    assert _run("param_types('ax: Axes\\n    Target.')  # [('ax: Axes', '')]") == "[('ax: Axes', '')]"

def test_call_2():
    assert _run("param_types('a : int : extra\\n    d')  # [('a', 'int')]") == "[('a', 'int')]"

def test_call_3():
    assert _run("param_types('x : int\\nContinued text.')  # [('x', 'int'), ('Continued text.', '')]") == "[('x', 'int'), ('Continued text.', '')]"

def test_call_4():
    assert _run("param_types('\\nx : int')  # [('x', 'int')]") == "[('x', 'int')]"

def test_call_5():
    assert _run("param_types('')  # []") == '[]'

def test_call_6():
    assert _run("param_descriptions('palette : str\\n    Colors.\\n\\n      Nested.\\n\\nlegend : bool\\n')  # {'palette': 'Colors.\\n\\n  Nested.', 'legend': ''}") == "{'palette': 'Colors.\\n\\n  Nested.', 'legend': ''}"

def test_call_7():
    assert _run("param_descriptions('x, y : float\\n        Coordinates,\\n          indented.')  # {'x': 'Coordinates,\\n  indented.', 'y': 'Coordinates,\\n  indented.'}") == "{'x': 'Coordinates,\\n  indented.', 'y': 'Coordinates,\\n  indented.'}"

def test_call_8():
    assert _run("param_descriptions('a : int\\n    first\\na : str\\n    second')  # {'a': 'first'}") == "{'a': 'first'}"

def test_call_9():
    assert _run("docstring_paragraphs('Plot data.\\n  More here.\\n   \\nSecond para.\\n\\n\\nThird.')  # [(0, 'Plot data. More here.'), (3, 'Second para.'), (6, 'Third.')]") == "[(0, 'Plot data. More here.'), (3, 'Second para.'), (6, 'Third.')]"

def test_call_10():
    assert _run("docstring_paragraphs('\\n\\nOnly.')  # [(2, 'Only.')]") == "[(2, 'Only.')]"

def test_call_11():
    assert _run("docstring_paragraphs('a\\n\\n')  # [(0, 'a')]") == "[(0, 'a')]"

def test_call_12():
    assert _run("docstring_paragraphs('')  # []") == '[]'
