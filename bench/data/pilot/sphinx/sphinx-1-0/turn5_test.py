import importlib

_mod = importlib.import_module('sphinx.domains.python.type_param_docblock')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'import token\nfrom sphinx.domains.python._annotations import _TypeParameterListParser\nfrom sphinx.domains.python.signature_layout import operator_spacing\nfrom sphinx.domains.python.type_param_segments import spec_segments\nfrom sphinx.pycode.parser import dedent_docstring\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run("declaration_outline('') == []") == 'True'

def test_call_1():
    assert _run("declaration_outline('T: int = str') == [(1, 0, ['T', 'int', 'str'])]") == 'True'

def test_call_2():
    assert _run("declaration_outline('    T: int\\n    U = str\\n\\t*Ts') == [(1, 0, ['T', 'int']), (2, 0, ['U', 'str']), (3, 4, ['*Ts'])]") == 'True'

def test_call_3():
    assert _run("declaration_outline('\\n\\n  K: (int, str)\\n\\n  V = list[K]\\n') == [(1, 0, ['K', '(int, str)']), (3, 0, ['V', 'list[K]'])]") == 'True'

def test_call_4():
    assert _run("declaration_outline('T: int, *Ts, **P') == [(1, 0, ['T', 'int', '*Ts', '** P'])]") == 'True'

def test_call_5():
    assert _run("declaration_outline('N = A*B, M = *Ts') == [(1, 0, ['N', 'A * B', 'M', '*Ts'])]") == 'True'

def test_call_6():
    assert _run("operator_styles_by_line('T: int | str = None\\nU: (int, str)') == [(1, ':', 'after'), (1, '|', 'both'), (1, '=', 'both'), (2, ':', 'after'), (2, '(', 'none'), (2, ',', 'after'), (2, ')', 'none')]") == 'True'

def test_call_7():
    assert _run("operator_styles_by_line('   \\n') == []") == 'True'

def test_call_8():
    assert _run("operator_styles_by_line('*Ts\\nT = Callable[..., int]') == [(1, '*', 'both'), (2, '=', 'both'), (2, '[', 'none'), (2, '...', 'none'), (2, ',', 'after'), (2, ']', 'none')]") == 'True'

def test_call_9():
    assert _run("normalised_declarations('T:int|str\\n  *Ts\\n**P') == [(1, 'T: int | str', True), (2, '*Ts', False), (3, '** P', True)]") == 'True'

def test_call_10():
    assert _run("normalised_declarations('N = A*B, M = *Ts') == [(1, 'N = A * B, M = *Ts', True)]") == 'True'

def test_call_11():
    assert _run("normalised_declarations('A=int\\n      \\nB = str') == [(1, 'A = int', True), (3, 'B = str', False)]") == 'True'

def test_call_12():
    assert _run("normalised_declarations('\\n\\n') == []") == 'True'
