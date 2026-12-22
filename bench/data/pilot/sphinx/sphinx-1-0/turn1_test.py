import importlib

_mod = importlib.import_module('sphinx.domains.python.signature_xrefs')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'from types import SimpleNamespace\nfrom sphinx import addnodes\nfrom sphinx.domains.python._annotations import _parse_annotation, _parse_arglist, type_to_xref\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run("annotation_xrefs('Optional[int]')  # [('class', 'int', 'int'), ('obj', 'None', 'None')]") == "[('class', 'int', 'int'), ('obj', 'None', 'None')]"

def test_call_1():
    assert _run("annotation_xrefs('typing.List[str]')  # [('obj', 'typing.List', 'List'), ('class', 'str', 'str')]") == "[('obj', 'typing.List', 'List'), ('class', 'str', 'str')]"

def test_call_2():
    assert _run("annotation_xrefs('~collections.OrderedDict')  # [('class', 'collections.OrderedDict', 'OrderedDict')]") == "[('class', 'collections.OrderedDict', 'OrderedDict')]"

def test_call_3():
    assert _run('annotation_xrefs("Literal[\'a\', 1]")  # [(\'class\', \'Literal\', \'Literal\')]') == "[('class', 'Literal', 'Literal')]"

def test_call_4():
    assert _run('annotation_xrefs("Literal[\'a\', 1]", short_literals=True)  # []') == '[]'

def test_call_5():
    assert _run("annotation_xrefs('foo bar')  # [('class', 'foo bar', 'foo bar')]") == "[('class', 'foo bar', 'foo bar')]"

def test_call_6():
    assert _run("signature_outline('a, b=1, *args, c: int = 2, **kw')  # ['a', 'b=1', '*args', 'c: int = 2', '**kw']") == "['a', 'b=1', '*args', 'c: int = 2', '**kw']"

def test_call_7():
    assert _run("signature_outline('a, /, b, *, c')  # ['a', '/', 'b', '*', 'c']") == "['a', '/', 'b', '*', 'c']"

def test_call_8():
    assert _run("signature_outline('x: Optional[str] = None')  # ['x: str | None = None']") == "['x: str | None = None']"

def test_call_9():
    assert _run("signature_outline('')  # []") == '[]'

def test_call_10():
    assert _run("type_reference_summary('pkg.mod.Thing', unqualified=True)  # ('class', 'pkg.mod.Thing', False, 'Thing', 'pkg.mod.Thing')") == "('class', 'pkg.mod.Thing', False, 'Thing', 'pkg.mod.Thing')"

def test_call_11():
    assert _run("type_reference_summary('~pkg.mod.Thing')  # ('class', 'pkg.mod.Thing', False, 'Thing', 'Thing')") == "('class', 'pkg.mod.Thing', False, 'Thing', 'Thing')"

def test_call_12():
    assert _run("type_reference_summary('.Thing', unqualified=True)  # ('class', 'Thing', True, 'Thing', 'Thing')") == "('class', 'Thing', True, 'Thing', 'Thing')"

def test_call_13():
    assert _run("type_reference_summary('typing.Any')  # ('obj', 'typing.Any', False, 'Any', 'Any')") == "('obj', 'typing.Any', False, 'Any', 'Any')"
