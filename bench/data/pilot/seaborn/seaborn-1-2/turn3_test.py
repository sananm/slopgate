import importlib

_mod = importlib.import_module('seaborn.external.docsections')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'import textwrap\nfrom seaborn.external.docscrape import NumpyDocString, Reader\nfrom seaborn.external.docaudit import check_params\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run("docstring_outline('Summary line.\\n\\nParameters\\n----------\\nx : int\\n    The x.\\ny, z : float\\n    Coords.\\n\\nReturns\\n-------\\nint\\n    Result.\\n\\nnotes\\n-----\\nFirst para.\\n\\n\\nSecond para.')  # -> [('Parameters', 2), ('Returns', 1), ('Notes', 3)]") == "[('Parameters', 2), ('Returns', 1), ('Notes', 3)]"

def test_call_1():
    assert _run("docstring_outline('Summary.\\n\\nNotes\\n---\\nText.')  # -> []") == '[]'

def test_call_2():
    assert _run("docstring_outline('')  # -> []") == '[]'

def test_call_3():
    assert _run("docstring_outline('    Summary.\\n\\n    Yields\\n    ------\\n    a : int\\n        A.\\n    b\\n\\n    yields\\n    ------\\n    c : str')  # -> [('Yields', 2), ('Yields', 1)]") == "[('Yields', 2), ('Yields', 1)]"

def test_call_4():
    assert _run("return_entries('Summary line.\\n\\nParameters\\n----------\\nx : int\\n    The x.\\ny, z : float\\n    Coords.\\n\\nReturns\\n-------\\nint\\n    Result.\\n\\nnotes\\n-----\\nFirst para.\\n\\n\\nSecond para.')  # -> [('', 'int', 'Result.')]") == "[('', 'int', 'Result.')]"

def test_call_5():
    assert _run("return_entries('Summary.\\n\\nReturns\\n-------\\nout : ndarray : extra\\n    Values\\n    here.\\nn : int')  # -> [('out', 'ndarray', 'Values'), ('n', 'int', '')]") == "[('out', 'ndarray', 'Values'), ('n', 'int', '')]"

def test_call_6():
    assert _run("return_entries('Summary.\\n\\nYields\\n------\\nint\\n    Next value.\\n\\n    More.')  # -> [('', 'int', 'Next value.')]") == "[('', 'int', 'Next value.')]"

def test_call_7():
    assert _run("return_entries('Just a summary.')  # -> []") == '[]'

def test_call_8():
    assert _run("return_entries('Summary.\\n\\nreturns\\n-------\\nx : int\\n\\nYields\\n------\\ny : int')  # -> [('x', 'int', '')]") == "[('x', 'int', '')]"

def test_call_9():
    assert _run("audit_docstring('Summary line.\\n\\nParameters\\n----------\\nx : int\\n    The x.\\ny, z : float\\n    Coords.', ['x', 'y', 'z'])  # -> {'missing': [], 'extra': [], 'duplicated': []}") == "{'missing': [], 'extra': [], 'duplicated': []}"

def test_call_10():
    assert _run("audit_docstring('Summary.\\n\\nParameters\\n----------\\ndata : DataFrame\\n    Input.\\nhue\\nx : str\\n\\nOther Parameters\\n----------------\\nx : str\\n    Again.\\nkwargs\\n    Passed on.', ['data', 'hue', 'x', 'palette'])  # -> {'missing': ['hue', 'x', 'palette'], 'extra': ['kwargs'], 'duplicated': ['x']}") == "{'missing': ['hue', 'x', 'palette'], 'extra': ['kwargs'], 'duplicated': ['x']}"

def test_call_11():
    assert _run("audit_docstring('    Summary.\\n\\n    parameters\\n    ----------\\n    a, b : int\\n        Values.\\n    a\\n        Again.', ['a'])  # -> {'missing': [], 'extra': ['b'], 'duplicated': ['a']}") == "{'missing': [], 'extra': ['b'], 'duplicated': ['a']}"

def test_call_12():
    assert _run("audit_docstring('Summary only.', ['x'])  # -> {'missing': ['x'], 'extra': [], 'duplicated': []}") == "{'missing': ['x'], 'extra': [], 'duplicated': []}"
