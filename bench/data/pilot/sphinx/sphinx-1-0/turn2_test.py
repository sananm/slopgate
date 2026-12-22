import importlib

_mod = importlib.import_module('sphinx.domains.python.type_param_outline')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'from inspect import Parameter\nfrom types import SimpleNamespace\nfrom sphinx.domains.python._annotations import _parse_arglist, _parse_type_list, _TypeParameterListParser\nfrom sphinx.domains.python.signature_xrefs import annotation_xrefs\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run("type_param_specs('T, *Ts, **P')  # -> [('T', 'POSITIONAL_OR_KEYWORD', None, None), ('Ts', 'VAR_POSITIONAL', None, None), ('P', 'VAR_KEYWORD', None, None)]") == "[('T', 'POSITIONAL_OR_KEYWORD', None, None), ('Ts', 'VAR_POSITIONAL', None, None), ('P', 'VAR_KEYWORD', None, None)]"

def test_call_1():
    assert _run("type_param_specs('T: int|str = int')  # -> [('T', 'POSITIONAL_OR_KEYWORD', 'int | str', 'int')]") == "[('T', 'POSITIONAL_OR_KEYWORD', 'int | str', 'int')]"

def test_call_2():
    assert _run("type_param_specs('K: (int, str), V=list[K]')  # -> [('K', 'POSITIONAL_OR_KEYWORD', '(int, str)', None), ('V', 'POSITIONAL_OR_KEYWORD', None, 'list[K]')]") == "[('K', 'POSITIONAL_OR_KEYWORD', '(int, str)', None), ('V', 'POSITIONAL_OR_KEYWORD', None, 'list[K]')]"

def test_call_3():
    assert _run("type_param_specs('**P = [int, str]')  # -> [('P', 'VAR_KEYWORD', None, '[int, str]')]") == "[('P', 'VAR_KEYWORD', None, '[int, str]')]"

def test_call_4():
    assert _run("type_param_specs('   ')  # -> []") == '[]'

def test_call_5():
    assert _run("bound_xrefs('T: typing.Hashable, U, V: Optional[int]')  # -> [('T', 'obj', 'typing.Hashable', 'Hashable'), ('V', 'class', 'int', 'int'), ('V', 'obj', 'None', 'None')]") == "[('T', 'obj', 'typing.Hashable', 'Hashable'), ('V', 'class', 'int', 'int'), ('V', 'obj', 'None', 'None')]"

def test_call_6():
    assert _run("bound_xrefs('T: ~collections.abc.Hashable')  # -> [('T', 'class', 'collections.abc.Hashable', 'Hashable')]") == "[('T', 'class', 'collections.abc.Hashable', 'Hashable')]"

def test_call_7():
    assert _run('bound_xrefs(\'T: Literal["a", "b"]\')  # -> [(\'T\', \'class\', \'Literal\', \'Literal\')]') == "[('T', 'class', 'Literal', 'Literal')]"

def test_call_8():
    assert _run('bound_xrefs(\'T: Literal["a", "b"]\', short_literals=True)  # -> []') == '[]'

def test_call_9():
    assert _run("bound_xrefs('T, *Ts')  # -> []") == '[]'

def test_call_10():
    assert _run("generic_signature_text('T: typing.Hashable, *Ts', 'a: Optional[T], /, b=1, *, c: int')  # -> '[T: Hashable, *Ts](a: T | None, /, b=1, *, c: int)'") == "'[T: Hashable, *Ts](a: T | None, /, b=1, *, c: int)'"

def test_call_11():
    assert _run("generic_signature_text('K: (int, str), V = list[K]', '')  # -> '[K: (int, str), V = list[K]]()'") == "'[K: (int, str), V = list[K]]()'"

def test_call_12():
    assert _run("generic_signature_text('', 'x')  # -> '(x)'") == "'(x)'"
