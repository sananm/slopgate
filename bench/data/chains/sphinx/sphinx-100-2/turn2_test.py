import importlib

_mod = importlib.import_module('sphinx._cli.invocation_probe')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'import contextlib\nimport io\nimport locale\nimport sys\nimport types\nfrom collections.abc import Mapping, Sequence\nimport sphinx._cli as _cli\nfrom sphinx._cli import run\nfrom sphinx._cli.routing import describe_subcommands\nfrom sphinx._cli.util import colour\nfrom sphinx._cli.util.colour import disable_colour, enable_colour\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run("summarise_commands({'build': 'Build docs.\\n\\nLong text.', 'clean': None})  # -> [('build', 'Build docs.'), ('clean', None)]") == "[('build', 'Build docs.'), ('clean', None)]"

def test_call_1():
    assert _run("summarise_commands({'b': '  Two\\nlines\\n\\nmore', 'a': 'x'})  # -> [('b', 'Two\\nlines'), ('a', 'x')]") == "[('b', 'Two\\nlines'), ('a', 'x')]"

def test_call_2():
    assert _run("summarise_commands({'z': 'A\\n \\nB', 'e': '\\n\\nHidden'})  # -> [('z', 'A\\n \\nB'), ('e', '')]") == "[('z', 'A\\n \\nB'), ('e', '')]"

def test_call_3():
    assert _run('summarise_commands({})  # -> []') == '[]'

def test_call_4():
    assert _run("exit_code(['probe', '-a'], ['-a', '-b'])  # -> 1") == '1'

def test_call_5():
    assert _run("exit_code(['PROBE', '-a', '-b', '-c'], ['-a', '-b', '-c'])  # -> 3") == '3'

def test_call_6():
    assert _run("exit_code([], ['-a'])  # -> 0") == '0'

def test_call_7():
    assert _run("exit_code(['probe', '-V', '-a'], ['-a'])  # -> 0") == '0'

def test_call_8():
    assert _run("exit_code(['probe', '--nope'], ['-a'])  # -> 2") == '2'

def test_call_9():
    assert _run("exit_code(['probe', '-h'], [])  # -> 0") == '0'

def test_call_10():
    assert _run("exit_code(['other', '-a'], ['-a'])  # -> 2") == '2'

def test_call_11():
    assert _run("exit_code(['-v', 'probe', '-a'], ['-a'])  # -> 1") == '1'

def test_call_12():
    assert _run("help_exit_codes({'build': 'Build.', 'Lint': 'Check.', 'clean': None})  # -> {'build': 0, 'Lint': 2, 'clean': 2}") == "{'build': 0, 'Lint': 2, 'clean': 2}"

def test_call_13():
    assert _run("help_exit_codes({'help': None, 'pct': '%(prog)s at 50%', 'ok': 'Run %(prog)s.'})  # -> {'help': 0, 'pct': 2, 'ok': 0}") == "{'help': 0, 'pct': 2, 'ok': 0}"
