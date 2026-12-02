import importlib

_mod = importlib.import_module('seaborn.external.docheaders')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'import re\nimport textwrap\nfrom seaborn.external.docscrape import NumpyDocString, Reader\nfrom seaborn.external.docsplit import docstring_summary\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run('section_title_lines("Summary.\\n\\nParameters\\n----------\\nx : int\\n    Value.\\n\\nNotes\\n-----\\nText.")  # [(2, \'Parameters\'), (7, \'Notes\')]') == "[(2, 'Parameters'), (7, 'Notes')]"

def test_call_1():
    assert _run('section_title_lines("Summary.\\n\\nSee Also\\n-----\\nfoo\\n\\nNotes\\n=====\\nText.")  # [(6, \'Notes\')]') == "[(6, 'Notes')]"

def test_call_2():
    assert _run('short_underlines("Summary.\\n\\nSee Also\\n-----\\nfoo\\n\\nNotes\\n=====\\nText.")  # [(2, \'See Also\', 8, 5)]') == "[(2, 'See Also', 8, 5)]"

def test_call_3():
    assert _run('summary_bounds("Summary.\\n\\nSee Also\\n-----\\nfoo\\n\\nNotes\\n=====\\nText.")  # {\'signature\': None, \'summary\': (0, 1), \'extended\': (2, 5)}') == "{'signature': None, 'summary': (0, 1), 'extended': (2, 5)}"

def test_call_4():
    assert _run('section_title_lines("Summary.\\n\\nA\\n- first\\n- second\\n\\nMore text.")  # [(2, \'A\')]') == "[(2, 'A')]"

def test_call_5():
    assert _run('summary_bounds("plot(x, y)\\n\\nDraw a plot.\\n\\nLonger text\\nhere.\\n\\nNotes\\n-----\\nN.")  # {\'signature\': (0, 1), \'summary\': (2, 3), \'extended\': (4, 6)}') == "{'signature': (0, 1), 'summary': (2, 3), 'extended': (4, 6)}"

def test_call_6():
    assert _run('summary_bounds("f(x)\\n\\nParameters\\n----------\\nx : int")  # {\'signature\': (0, 1), \'summary\': (0, 1), \'extended\': None}') == "{'signature': (0, 1), 'summary': (0, 2), 'extended': None}"

def test_call_7():
    assert _run('summary_bounds("a, b = f(x)\\n\\ng(y)\\n\\nCompute.")  # {\'signature\': (2, 3), \'summary\': (4, 5), \'extended\': None}') == "{'signature': (2, 3), 'summary': (4, 5), 'extended': None}"

def test_call_8():
    assert _run('summary_bounds("f(x)")  # {\'signature\': (0, 1), \'summary\': None, \'extended\': None}') == "{'signature': (0, 1), 'summary': None, 'extended': None}"

def test_call_9():
    assert _run('summary_bounds("Notes\\n-----\\nText.")  # {\'signature\': None, \'summary\': None, \'extended\': None}') == "{'signature': None, 'summary': None, 'extended': None}"

def test_call_10():
    assert _run('section_title_lines("\\n    Summary.\\n\\n    .. index:: plot\\n       foo\\n\\n    Returns\\n    -------\\n    int")  # [(3, \'.. index:: plot\'), (6, \'Returns\')]') == "[(3, '.. index:: plot'), (6, 'Returns')]"

def test_call_11():
    assert _run('short_underlines("Summary.\\n\\nExamples\\n=======\\n>>> f()\\n\\nWarnings\\n----------")  # [(2, \'Examples\', 8, 7)]') == "[(2, 'Examples', 8, 7)]"

def test_call_12():
    assert _run('short_underlines("")  # []') == '[]'

def test_call_13():
    assert _run('section_title_lines("Notes\\n---\\nBody\\n\\nSee Also\\n--------")  # [(4, \'See Also\')]') == "[(4, 'See Also')]"
