import importlib

_mod = importlib.import_module('sphinx.domains.python._index_text_preview')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'from types import SimpleNamespace\nfrom sphinx import addnodes\nfrom sphinx.domains.python import PyClasslike, PyFunction, PyVariable\nfrom sphinx.domains.python._heading_preview import data_index_texts\nfrom sphinx.domains.python._object import py_sig_re\nfrom sphinx.domains.python._target_preview import qualify_signature\nfrom sphinx.locale import _\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run("data_heading('MAX', 'int', '10', module='pkg')  # 'pkg.MAX: int = 10'") == "'pkg.MAX: int = 10'"

def test_call_1():
    assert _run("data_heading('MAX', 'int | None', module='pkg', current_class='Config')  # 'MAX: int | None'") == "'MAX: int | None'"

def test_call_2():
    assert _run("data_heading('consts.PI', value='3.14', module='pkg')  # 'consts.PI = 3.14'") == "'consts.PI = 3.14'"

def test_call_3():
    assert _run("data_heading('VERSION')  # 'VERSION'") == "'VERSION'"

def test_call_4():
    assert _run("data_heading('not valid!')  # None") == 'None'

def test_call_5():
    assert _run("classlike_index_texts(['Inner', 'bad sig'], 'class', module='pkg', current_class='Outer')  # [('Outer.Inner', 'Outer.Inner (class in pkg)')]") == "[('Outer.Inner', 'Outer.Inner (class in pkg)')]"

def test_call_6():
    assert _run("classlike_index_texts(['Widget'], 'class')  # [('Widget', 'Widget (built-in class)')]") == "[('Widget', 'Widget (built-in class)')]"

def test_call_7():
    assert _run("classlike_index_texts(['ParseError', 'errors.Timeout'], 'exception', module='pkg')  # [('ParseError', 'ParseError'), ('errors.Timeout', 'errors.Timeout')]") == "[('ParseError', 'ParseError'), ('errors.Timeout', 'errors.Timeout')]"

def test_call_8():
    assert _run("general_index_preview([('data', 'LIMIT'), ('function', 'run(x)'), ('exception', 'Oops'), ('class', 'Thing')], module='pkg')  # [('single', 'LIMIT (in module pkg)'), ('single', 'run() (in module pkg)'), ('single', 'Oops'), ('single', 'Thing (class in pkg)')]") == "[('single', 'LIMIT (in module pkg)'), ('single', 'run() (in module pkg)'), ('single', 'Oops'), ('single', 'Thing (class in pkg)')]"

def test_call_9():
    assert _run("general_index_preview([('function', 'main()'), ('data', 'DEBUG'), ('class', 'Base')])  # [('pair', 'built-in function; main()'), ('single', 'DEBUG (built-in variable)'), ('single', 'Base (built-in class)')]") == "[('pair', 'built-in function; main()'), ('single', 'DEBUG (built-in variable)'), ('single', 'Base (built-in class)')]"

def test_call_10():
    assert _run("general_index_preview([('function', 'helper'), ('method', 'go()'), ('data', '???')], module='pkg', current_class='Tool')  # [('single', 'Tool.helper() (in module pkg)')]") == "[('single', 'Tool.helper() (in module pkg)')]"

def test_call_11():
    assert _run('general_index_preview([])  # []') == '[]'
