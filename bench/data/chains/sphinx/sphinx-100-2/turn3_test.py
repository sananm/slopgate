import importlib

_mod = importlib.import_module('sphinx._cli.subcommand_parity')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'import contextlib\nimport io\nimport locale\nimport sys\nimport types\nfrom collections.abc import Mapping, Sequence\nimport sphinx._cli as _cli\nfrom sphinx._cli import _create_sub_parser, _load_subcommand, run\nfrom sphinx._cli.invocation_probe import exit_code\nfrom sphinx._cli.util import colour\nfrom sphinx._cli.util.colour import disable_colour, enable_colour\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run("direct_status([], ['--verbose'])  # 0") == '0'

def test_call_1():
    assert _run("direct_status(['--verbose', '-q'], ['--verbose', '-q'])  # 2") == '2'

def test_call_2():
    assert _run("direct_status(['--verb'], ['--verbose'])  # 2") == '2'

def test_call_3():
    assert _run("direct_status(['--help'], [])  # 0") == '0'

def test_call_4():
    assert _run("direct_status(['-V'], ['--fast'])  # 2") == '2'

def test_call_5():
    assert _run("direct_status(['-v', '--fast'], ['-v', '--fast'])  # 2") == '2'

def test_call_6():
    assert _run("entry_mismatches([['-V'], ['--help'], ['--fast'], []], ['--fast'])  # [(0, 2, 0)]") == '[(0, 2, 0)]'

def test_call_7():
    assert _run("entry_mismatches([['--version'], ['--version', '--fast']], ['--version', '--fast'])  # [(0, 1, 0), (1, 2, 0)]") == '[(0, 1, 0), (1, 2, 0)]'

def test_call_8():
    assert _run("entry_mismatches([['-V', '-h'], ['--verb']], ['--verbose'])  # []") == '[]'

def test_call_9():
    assert _run("entry_mismatches([], ['--fast'])  # []") == '[]'

def test_call_10():
    assert _run("loader_failures({'probe': 'json'}, ['probe', 'Probe', 'HELP', '-V'])  # [('AttributeError', 2), ('ValueError', 2), ('ValueError', 0), ('ValueError', 0)]") == "[('AttributeError', 2), ('ValueError', 2), ('ValueError', 0), ('ValueError', 0)]"

def test_call_11():
    assert _run("loader_failures({'x': '_sphinx_absent_module'}, ['x', 'y'])  # [('ModuleNotFoundError', 2), ('ValueError', 2)]") == "[('ModuleNotFoundError', 2), ('ValueError', 2)]"
