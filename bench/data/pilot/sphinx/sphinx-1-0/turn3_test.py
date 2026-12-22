import importlib

_mod = importlib.import_module('sphinx.domains.python.type_param_segments')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'from inspect import Parameter\nimport token\nfrom sphinx.domains.python._annotations import _TypeParameterListParser\nfrom sphinx.domains.python.type_param_outline import bound_xrefs\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run("spec_segments('T: int|str=str')  # ['T', 'int | str', 'str']") == "['T', 'int | str', 'str']"

def test_call_1():
    assert _run("spec_segments('K, V: dict[str,int]')  # ['K', 'V', 'dict[str, int]']") == "['K', 'V', 'dict[str, int]']"

def test_call_2():
    assert _run("spec_segments('*Ts, **P')  # ['*Ts', '** P']") == "['*Ts', '** P']"

def test_call_3():
    assert _run("spec_segments('T = tuple[ *Ts ]')  # ['T', 'tuple[*Ts]']") == "['T', 'tuple[*Ts]']"

def test_call_4():
    assert _run("spec_segments('N = -1')  # ['N', '- 1']") == "['N', '- 1']"

def test_call_5():
    assert _run("spec_segments('T,')  # ['T']") == "['T']"

def test_call_6():
    assert _run("spec_segments('   ')  # []") == '[]'

def test_call_7():
    assert _run("subscript_arguments('dict[str,list[int]]')  # ['str', 'list[int]']") == "['str', 'list[int]']"

def test_call_8():
    assert _run("subscript_arguments('Callable[[int,str],bool]')  # ['[int, str]', 'bool']") == "['[int, str]', 'bool']"

def test_call_9():
    assert _run('subscript_arguments(\'Literal[-1, "a"]\')  # [\'- 1\', \'"a"\']') == '[\'- 1\', \'"a"\']'

def test_call_10():
    assert _run("subscript_arguments('tuple[int,]')  # ['int']") == "['int']"

def test_call_11():
    assert _run("subscript_arguments('int')  # []") == '[]'

def test_call_12():
    assert _run("constraint_breakdown('T: (int, list[str]), U, V: int | None')  # [('T', ('int', 'list[str]'), ('int', 'list', 'str')), ('V', ('int | None',), ('int', 'None'))]") == "[('T', ('int', 'list[str]'), ('int', 'list', 'str')), ('V', ('int | None',), ('int', 'None'))]"

def test_call_13():
    assert _run("constraint_breakdown('S: (str, bytes) = str')  # [('S', ('str', 'bytes'), ('str', 'bytes'))]") == "[('S', ('str', 'bytes'), ('str', 'bytes'))]"

def test_call_14():
    assert _run("constraint_breakdown('T, *Ts')  # []") == '[]'
