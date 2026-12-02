import importlib

_mod = importlib.import_module('seaborn.external.docsplit')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'import textwrap\nfrom seaborn.external.docscrape import NumpyDocString, Reader\nfrom seaborn.external.docsections import docstring_outline\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run("docstring_summary('Add two numbers.\\n\\nLonger text here\\nspanning lines.\\n\\nParameters\\n----------\\nx : int\\n')  # ('', 'Add two numbers.', 'Longer text here\\nspanning lines.')") == "('', 'Add two numbers.', 'Longer text here\\nspanning lines.')"

def test_call_1():
    assert _run("docstring_summary('plot(x, y=None)\\n\\nDraw a plot.\\nSecond line.')  # ('plot(x, y=None)', 'Draw a plot. Second line.', '')") == "('plot(x, y=None)', 'Draw a plot. Second line.', '')"

def test_call_2():
    assert _run("docstring_summary('f(a)\\n\\nParameters\\n----------\\na : int')  # ('f(a)', 'f(a)', '')") == "('f(a)', 'f(a)', '')"

def test_call_3():
    assert _run("docstring_summary('Notes\\n-----\\nSome note.')  # ('', '', '')") == "('', '', '')"

def test_call_4():
    assert _run("docstring_summary('Summary line.\\n\\nNotes\\n---\\nText.')  # ('', 'Summary line.', 'Notes\\n---\\nText.')") == "('', 'Summary line.', 'Notes\\n---\\nText.')"

def test_call_5():
    assert _run("docstring_summary('    Short.\\n\\n    Para one.\\n\\n\\n    Para two.\\n    ')  # ('', 'Short.', 'Para one.\\n\\nPara two.')") == "('', 'Short.', 'Para one.\\n\\nPara two.')"

def test_call_6():
    assert _run("docstring_summary('x, y = func(a)\\n\\nDo it.')  # ('x, y = func(a)', 'Do it.', '')") == "('x, y = func(a)', 'Do it.', '')"

def test_call_7():
    assert _run("raw_sections('Summary.\\n\\nparameters\\n----------\\nx : int\\n    The x.\\n\\n\\n    More.\\n\\nsee also\\n--------\\nfoo\\n')  # [('Parameters', 'x : int\\n    The x.\\n\\n    More.'), ('See Also', 'foo')]") == "[('Parameters', 'x : int\\n    The x.\\n\\n    More.'), ('See Also', 'foo')]"

def test_call_8():
    assert _run("raw_sections('Title.\\n\\nNOTES\\n=====\\n\\nFirst.\\n\\n.. index:: plot\\n   :refguide: x')  # [('Notes', 'First.'), ('.. index:: plot', '   :refguide: x')]") == "[('Notes', 'First.'), ('.. index:: plot', '   :refguide: x')]"

def test_call_9():
    assert _run("raw_sections('Just a summary.')  # []") == '[]'

def test_call_10():
    assert _run("raw_sections('Returns\\n-------')  # [('Returns', '')]") == "[('Returns', '')]"

def test_call_11():
    assert _run("section_spans('Summary.\\n\\nparameters\\n----------\\nx : int\\n    The x.\\n\\n\\n    More.\\n\\nsee also\\n--------\\nfoo\\n')  # [('Parameters', 2, 9), ('See Also', 10, 13)]") == "[('Parameters', 2, 9), ('See Also', 10, 13)]"

def test_call_12():
    assert _run("section_spans('\\n    Summary.\\n\\n    Notes\\n    -----\\n    A note.\\n\\n\\n    Examples\\n    --------\\n    >>> x\\n    ')  # [('Notes', 3, 6), ('Examples', 8, 11)]") == "[('Notes', 3, 6), ('Examples', 8, 11)]"

def test_call_13():
    assert _run("section_spans('Summary.\\n\\nNotes\\n---\\nText.')  # []") == '[]'
