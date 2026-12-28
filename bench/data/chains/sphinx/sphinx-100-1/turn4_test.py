import importlib

_mod = importlib.import_module('sphinx.domains.python._heading_preview')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'from types import SimpleNamespace\nfrom sphinx import addnodes\nfrom sphinx.domains.python import PyClassMethod, PyDecoratorFunction, PyDecoratorMethod, PyStaticMethod, PythonDomain, PyVariable\nfrom sphinx.domains.python._index_preview import signature_label\nfrom sphinx.domains.python._object import PyObject, py_sig_re\nfrom sphinx.domains.python._target_preview import qualify_signature\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run("heading_label('deco', 'decorator') == '@deco'") == 'True'

def test_call_1():
    assert _run("heading_label('deco(arg)', 'decorator', module='pkg', flags=('async',)) == '@async pkg.deco'") == 'True'

def test_call_2():
    assert _run("heading_label('Widget', 'class', module='ui', flags=('abstract', 'final')) == 'final abstract class ui.Widget'") == 'True'

def test_call_3():
    assert _run("heading_label('run(self)', 'method', current_class='Task', flags=('async', 'final')) == 'final async run'") == 'True'

def test_call_4():
    assert _run("heading_label('from_dict', 'classmethod', current_class='Config') == 'classmethod from_dict'") == 'True'

def test_call_5():
    assert _run("heading_label('helper', 'staticmethod', current_class='Util', flags=('final',)) == 'final static helper'") == 'True'

def test_call_6():
    assert _run("heading_label('wrap', 'decoratormethod', current_class='Hooks', flags=('classmethod',)) == '@classmethod wrap'") == 'True'

def test_call_7():
    assert _run("heading_label('not a sig!', 'function') is None") == 'True'

def test_call_8():
    assert _run("heading_label('pkg', 'module') is None") == 'True'

def test_call_9():
    assert _run("prefix_keywords('method', ('staticmethod', 'abstract', 'async')) == ('abstractmethod', 'async', 'static')") == 'True'

def test_call_10():
    assert _run("prefix_keywords('classmethod') == ('classmethod',)") == 'True'

def test_call_11():
    assert _run("prefix_keywords('exception', ('final',)) == ('final', 'exception')") == 'True'

def test_call_12():
    assert _run("data_index_texts(['MAX', 'Config.debug', 'bad sig!'], module='settings') == [('MAX', 'MAX (in module settings)'), ('Config.debug', 'Config.debug (in module settings)')]") == 'True'

def test_call_13():
    assert _run("data_index_texts(['VERSION', 'x'], current_class='Box') == [('Box.VERSION', 'Box.VERSION (built-in variable)'), ('Box.x', 'Box.x (built-in variable)')]") == 'True'
