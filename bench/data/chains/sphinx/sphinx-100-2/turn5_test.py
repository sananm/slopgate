import importlib

_mod = importlib.import_module('sphinx._cli.lazy_messages')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'from collections.abc import Mapping, Sequence\nfrom gettext import NullTranslations\nimport sphinx.locale as _locale\nfrom sphinx._cli.console_catalogs import console_registry_keys\nfrom sphinx.locale import _TranslationProxy, get_translation, init\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run("deferred_state('Done', 'sphinx', 'console', []) == ('sphinx', 'console', 'Done')") == 'True'

def test_call_1():
    assert _run("deferred_state('Done', 'sphinx', 'console', ['sphinx']) is None") == 'True'

def test_call_2():
    assert _run("deferred_state('Done', 'sphinx', 'general', ['sphinx']) == ('sphinx', 'general', 'Done')") == 'True'

def test_call_3():
    assert _run("deferred_state('', 'ext', 'console', ['sphinx']) == ('ext', 'console', '')") == 'True'

def test_call_4():
    assert _run("unresolved_messages([('sphinx', 'console', 'a'), ('sphinx', 'general', 'b'), ('ext', 'console', 'c')], ['sphinx']) == [1, 2]") == 'True'

def test_call_5():
    assert _run("unresolved_messages([('console', 'sphinx', 'a')], ['sphinx']) == [0]") == 'True'

def test_call_6():
    assert _run("unresolved_messages([], ['sphinx']) == []") == 'True'

def test_call_7():
    assert _run("unresolved_messages([('ext', 'console', 'x'), ('sphinx', 'console', 'y')], ['ext', 'sphinx'], '/nonexistent') == []") == 'True'

def test_call_8():
    assert _run("seeded_namespaces('sphinx', ['general', 'console'], {'console': True}) == {'general': (False, False), 'console': (True, True)}") == 'True'

def test_call_9():
    assert _run("seeded_namespaces('sphinx', ['console'], {'console': False}) == {'console': (False, False)}") == 'True'

def test_call_10():
    assert _run("seeded_namespaces('ext', ['general', 'general', 'console'], {}) == {'general': (False, False), 'console': (False, False)}") == 'True'

def test_call_11():
    assert _run("seeded_namespaces('sphinx', ['console'], {'general': True}) == {'console': (False, False)}") == 'True'
