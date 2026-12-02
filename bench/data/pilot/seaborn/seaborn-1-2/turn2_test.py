import importlib

_mod = importlib.import_module('seaborn.external.docaudit')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'from seaborn.external.docscrape import NumpyDocString, Reader\nfrom seaborn.external.docparams import param_descriptions\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run("locate_params('x : int\\n    The x.\\ny, z : float\\n\\n    Shared.\\n\\nw')  # [('x', 0, 2), ('y', 2, 6), ('z', 2, 6), ('w', 6, 7)]") == "[('x', 0, 2), ('y', 2, 6), ('z', 2, 6), ('w', 6, 7)]"

def test_call_1():
    assert _run("locate_params('')  # []") == '[]'

def test_call_2():
    assert _run("locate_params('\\na : int\\n  desc\\n')  # [('a', 1, 4)]") == "[('a', 1, 4)]"

def test_call_3():
    assert _run("locate_params('x: int\\n    note\\nb : str : extra')  # [('x: int', 0, 2), ('b', 2, 3)]") == "[('x: int', 0, 2), ('b', 2, 3)]"

def test_call_4():
    assert _run("summarize_params('x : int\\n    The x\\n    value.\\n\\n    More.\\ny\\n')  # {'x': 'The x value.', 'y': ''}") == "{'x': 'The x value.', 'y': ''}"

def test_call_5():
    assert _run("summarize_params('a : int\\n    Starts here\\ncontinues here\\n   \\n    tail')  # {'a': 'Starts here', 'continues here': 'tail'}") == "{'a': 'Starts here', 'continues here': 'tail'}"

def test_call_6():
    assert _run("summarize_params('p, q : bool\\n      Deep\\n    shallow\\n\\nq : int\\n    Other.')  # {'p': 'Deep shallow', 'q': 'Deep shallow'}") == "{'p': 'Deep shallow', 'q': 'Deep shallow'}"

def test_call_7():
    assert _run("summarize_params('')  # {}") == '{}'

def test_call_8():
    assert _run("check_params('x : int\\n    The x.\\ny : str\\nx : float\\n    Again.', ['x', 'y', 'z'])  # {'missing': ['y', 'z'], 'extra': [], 'duplicated': ['x']}") == "{'missing': ['y', 'z'], 'extra': [], 'duplicated': ['x']}"

def test_call_9():
    assert _run("check_params('a : int\\n    Starts here\\ncontinues here', ['a'])  # {'missing': [], 'extra': ['continues here'], 'duplicated': []}") == "{'missing': [], 'extra': ['continues here'], 'duplicated': []}"

def test_call_10():
    assert _run("check_params('', [])  # {'missing': [], 'extra': [], 'duplicated': []}") == "{'missing': [], 'extra': [], 'duplicated': []}"

def test_call_11():
    assert _run("check_params('m, n : int\\n    Both.\\nm : int', ['n', 'm', 'k'])  # {'missing': ['k'], 'extra': [], 'duplicated': ['m']}") == "{'missing': ['k'], 'extra': [], 'duplicated': ['m']}"
