import importlib

_mod = importlib.import_module('sphinx.domains.python._index_preview')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'import itertools\nfrom types import SimpleNamespace\nfrom sphinx import addnodes\nfrom sphinx.domains.python import PyFunction, PythonDomain\nfrom sphinx.domains.python._attribute_preview import function_reread_losses\nfrom sphinx.domains.python._target_preview import qualify_signature\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run("directive_index_entries('fetch(url)', 'function', 'mod')  # [('single', 'fetch() (in module mod)', 'mod.fetch')]") == "[('single', 'fetch() (in module mod)', 'mod.fetch')]"

def test_call_1():
    assert _run("directive_index_entries('fetch(url)', 'function')  # [('pair', 'built-in function; fetch()', 'fetch')]") == "[('pair', 'built-in function; fetch()', 'fetch')]"

def test_call_2():
    assert _run("directive_index_entries('fetch()', 'function', 'mod', taken_ids=['mod.fetch'])  # [('single', 'fetch() (in module mod)', 'id0')]") == "[('single', 'fetch() (in module mod)', 'id0')]"

def test_call_3():
    assert _run("directive_index_entries('fetch()', 'function', 'mod', flags=['no-index-entry'])  # []") == '[]'

def test_call_4():
    assert _run("directive_index_entries('draw(self)', 'method', 'mod', 'Widget', flags=['classmethod'])  # [('single', 'draw() (mod.Widget class method)', 'mod.Widget.draw')]") == "[('single', 'draw() (mod.Widget class method)', 'mod.Widget.draw')]"

def test_call_5():
    assert _run("directive_index_entries('Widget', 'class', 'mod')  # [('single', 'Widget (class in mod)', 'mod.Widget')]") == "[('single', 'Widget (class in mod)', 'mod.Widget')]"

def test_call_6():
    assert _run("directive_index_entries('Oops', 'exception')  # [('single', 'Oops', 'Oops')]") == "[('single', 'Oops', 'Oops')]"

def test_call_7():
    assert _run("directive_index_entries('-x', 'function')  # None") == 'None'

def test_call_8():
    assert _run("signature_label('fetch(url)', 'function', 'mod', flags=['async'])  # 'async mod.fetch'") == "'async mod.fetch'"

def test_call_9():
    assert _run("signature_label('draw()', 'method', 'mod', 'Widget', flags=['async', 'classmethod'])  # 'async classmethod draw'") == "'async classmethod draw'"

def test_call_10():
    assert _run("signature_label('Widget', 'class', 'mod', flags=['final'])  # 'final class mod.Widget'") == "'final class mod.Widget'"

def test_call_11():
    assert _run("reread_index_losses({'a': ['fetch()', 'store(x)'], 'b': ['fetch(y)']}, 'a', 'mod')  # [('single', 'store() (in module mod)', 'mod.store')]") == "[('single', 'store() (in module mod)', 'mod.store')]"

def test_call_12():
    assert _run("reread_index_losses({'a': ['fetch()', 'store(x)'], 'b': ['fetch(y)']}, 'b', 'mod')  # [('single', 'fetch() (in module mod)', 'mod.fetch')]") == "[('single', 'fetch() (in module mod)', 'mod.fetch')]"

def test_call_13():
    assert _run("reread_index_losses({'a': ['f()', 'f(x)']}, 'a')  # [('pair', 'built-in function; f()', 'id0')]") == "[('pair', 'built-in function; f()', 'id0')]"
