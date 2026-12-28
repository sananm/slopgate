import importlib

_mod = importlib.import_module('sphinx._cli.routing')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'import ast\nimport contextlib\nimport io\nimport re\nfrom collections.abc import Mapping, Sequence\nimport sphinx._cli as _cli\nfrom sphinx._cli import _create_sub_parser, _load_subcommand_descriptions, _parse_command\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run("resolve_invocation(['Build', '-b', 'html'], {'build': 'json'})  # -> ('run', 'build', ['-b', 'html'])") == "('run', 'build', ['-b', 'html'])"

def test_call_1():
    assert _run("resolve_invocation(['build', '-h'], {'build': 'json'})  # -> ('run', 'build', ['-h'])") == "('run', 'build', ['-h'])"

def test_call_2():
    assert _run("resolve_invocation(['build', '--version'], {'build': 'json'})  # -> ('version', None, [])") == "('version', None, [])"

def test_call_3():
    assert _run("resolve_invocation(['-h', '-V'], {'build': 'json'})  # -> ('version', None, [])") == "('version', None, [])"

def test_call_4():
    assert _run("resolve_invocation(['-q', 'build', 'src', 'out'], {'build': 'json'})  # -> ('run', 'build', ['src', 'out'])") == "('run', 'build', ['src', 'out'])"

def test_call_5():
    assert _run("describe_subcommands({'enc': 'json', 'tab': 'csv'})  # -> ([], ['enc', 'tab'])") == "([], ['enc', 'tab'])"

def test_call_6():
    assert _run('describe_subcommands({})  # -> ([], [])') == '([], [])'

def test_call_7():
    assert _run("subcommand_usage('Build', ['--fast', '--help', '--fast'])  # -> 'usage: sphinx build [-h] [--fast]'") == "'usage: sphinx build [-h] [--fast]'"

def test_call_8():
    assert _run("subcommand_usage('inspect', [])  # -> 'usage: sphinx inspect [-h]'") == "'usage: sphinx inspect [-h]'"
