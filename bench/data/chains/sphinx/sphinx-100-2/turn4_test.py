import importlib

_mod = importlib.import_module('sphinx._cli.console_catalogs')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'from collections.abc import Sequence\nimport sphinx.locale as _locale\nfrom sphinx._cli.invocation_probe import exit_code\nfrom sphinx._cli.subcommand_parity import direct_status\nfrom sphinx.locale import init_console\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run("console_registry_keys(['beta', 'alpha'], '/nonexistent-locale') == [('console', 'alpha'), ('console', 'beta')]") == 'True'

def test_call_1():
    assert _run("console_registry_keys(['gamma', 'gamma'], '/nonexistent-locale') == [('console', 'gamma')]") == 'True'

def test_call_2():
    assert _run('console_registry_keys([], None) == []') == 'True'

def test_call_3():
    assert _run("console_registry_keys(['zz_probe_catalog'], None) == [('console', 'zz_probe_catalog')]") == 'True'

def test_call_4():
    assert _run("translator_reuse(['beta', 'alpha', 'beta'], '/nonexistent-locale') == {'beta': (False, False), 'alpha': (False, False)}") == 'True'

def test_call_5():
    assert _run('translator_reuse([], None) == {}') == 'True'

def test_call_6():
    assert _run("guarded_statuses([[], ['--a'], ['--a', '--b']], ['--a', '--b']) == [(0, 0), (1, 1), (2, 2)]") == 'True'

def test_call_7():
    assert _run("guarded_statuses([['-V'], ['--version'], ['--help']], ['--a']) == [(2, 0), (2, 0), (0, 0)]") == 'True'

def test_call_8():
    assert _run("guarded_statuses([['--al'], ['--alpha', '--alpha'], ['extra']], ['--alpha']) == [(2, 2), (1, 1), (2, 2)]") == 'True'

def test_call_9():
    assert _run("guarded_statuses([], ['--a']) == []") == 'True'

def test_call_10():
    assert _run("(lambda m: (lambda before: guarded_statuses([['--a']], ['--a']) == [(1, 1)] and dict(m.translators) == before)(dict(m.translators)))(__import__('sphinx.locale', fromlist=['translators'])) == True") == 'True'

def test_call_11():
    assert _run("(lambda m: (lambda before: console_registry_keys(['delta'], None) == [('console', 'delta')] and dict(m.translators) == before)(dict(m.translators)))(__import__('sphinx.locale', fromlist=['translators'])) == True") == 'True'
