import importlib

_mod = importlib.import_module('sphinx.domains.python.signature_layout')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'import token\nfrom types import SimpleNamespace\nfrom sphinx import addnodes\nfrom sphinx.domains.python._annotations import _pseudo_parse_arglist, _TypeParameterListParser\nfrom sphinx.domains.python.type_param_segments import constraint_breakdown\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run("optional_parameter_depths('a, [b, [c]]')  # [('a', 0), ('b', 1), ('c', 2)]") == "[('a', 0), ('b', 1), ('c', 2)]"

def test_call_1():
    assert _run("optional_parameter_depths('x: int = 1, y=2')  # [('x: int = 1', 0), ('y=2', 0)]") == "[('x: int = 1', 0), ('y=2', 0)]"

def test_call_2():
    assert _run("optional_parameter_depths('default=[]')  # [('default=[]', 0)]") == "[('default=[]', 0)]"

def test_call_3():
    assert _run("optional_parameter_depths('items: list[int]')  # [('items: list[int]', 0)]") == "[('items: list[int]', 0)]"

def test_call_4():
    assert _run("optional_parameter_depths('a]')  # [('a]', 0)]") == "[('a]', 0)]"

def test_call_5():
    assert _run("optional_parameter_depths('')  # []") == '[]'

def test_call_6():
    assert _run("operator_spacing('dict[str, int | None] = {}')  # [('[', 'none'), (',', 'after'), ('|', 'both'), (']', 'none'), ('=', 'both'), ('{', 'none'), ('}', 'none')]") == "[('[', 'none'), (',', 'after'), ('|', 'both'), (']', 'none'), ('=', 'both'), ('{', 'none'), ('}', 'none')]"

def test_call_7():
    assert _run("operator_spacing('(x := 1) <= y')  # [('(', 'none'), (':=', 'none'), (')', 'none'), ('<=', 'both')]") == "[('(', 'none'), (':=', 'none'), (')', 'none'), ('<=', 'both')]"

def test_call_8():
    assert _run("operator_spacing('a -> b ... c')  # [('->', 'none'), ('...', 'none')]") == "[('->', 'none'), ('...', 'none')]"

def test_call_9():
    assert _run("operator_spacing('   ')  # []") == '[]'

def test_call_10():
    assert _run("constraint_operator_report('T: (int | None, str), U, V: list[int]')  # [('T', 2, ('|',)), ('V', 1, ())]") == "[('T', 2, ('|',)), ('V', 1, ())]"

def test_call_11():
    assert _run("constraint_operator_report('K: A & B ^ C = int | str')  # [('K', 1, ('&', '^'))]") == "[('K', 1, ('&', '^'))]"

def test_call_12():
    assert _run("constraint_operator_report('T: (int, str) | None')  # [('T', 1, ('|',))]") == "[('T', 1, ('|',))]"

def test_call_13():
    assert _run("constraint_operator_report('T, *Ts')  # []") == '[]'
