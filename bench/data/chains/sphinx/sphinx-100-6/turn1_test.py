import importlib

_mod = importlib.import_module('sphinx.transforms.post_transforms.code_block_preview')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'from types import SimpleNamespace\nfrom docutils import nodes\nfrom docutils.utils import new_document\nfrom sphinx import addnodes\nfrom sphinx.transforms.post_transforms.code import HighlightLanguageVisitor, TrimDoctestFlagsTransform\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run("assign_highlighting([(None, 'x = 1'), ('c', 'int x;')])  # -> [('default', False), ('c', False)]") == "[('default', False), ('c', False)]"

def test_call_1():
    assert _run("assign_highlighting([(None, 'a\\nb\\nc'), (None, 'a\\nb')], 'python', ('pycon', 3))  # -> [('pycon', True), ('pycon', False)]") == "[('pycon', True), ('pycon', False)]"

def test_call_2():
    assert _run("assign_highlighting([('rst', '')], highlight=('none', 1))  # -> [('rst', True)]") == "[('rst', True)]"

def test_call_3():
    assert _run('assign_highlighting([])  # -> []') == '[]'

def test_call_4():
    assert _run("trimmed_console_text('>>> f()  # doctest: +SKIP\\n1')  # -> '>>> f()\\n1'") == "'>>> f()\\n1'"

def test_call_5():
    assert _run("trimmed_console_text('>>> show()\\na\\n<BLANKLINE>\\nb')  # -> '>>> show()\\na\\n\\nb'") == "'>>> show()\\na\\n\\nb'"

def test_call_6():
    assert _run("trimmed_console_text('>>> show()\\na\\n\\n<BLANKLINE>', 'pycon')  # -> '>>> show()\\na\\n'") == "'>>> show()\\na\\n'"

def test_call_7():
    assert _run("trimmed_console_text(' >>> f()  # doctest: +SKIP', 'python')  # -> ' >>> f()  # doctest: +SKIP'") == "' >>> f()  # doctest: +SKIP'"

def test_call_8():
    assert _run("trimmed_console_text('x = 1  # doctest: +SKIP', 'pycon3')  # -> 'x = 1'") == "'x = 1'"

def test_call_9():
    assert _run("trimmed_console_text('>>> f()  # doctest: +SKIP', trim_doctest_flags=False)  # -> '>>> f()  # doctest: +SKIP'") == "'>>> f()  # doctest: +SKIP'"

def test_call_10():
    assert _run("trimmed_console_text('>>> f()  # doctest: +SKIP', trim_flags=True, trim_doctest_flags=False)  # -> '>>> f()'") == "'>>> f()'"

def test_call_11():
    assert _run("trimmed_console_text('>>> f()  # doctest: +SKIP', 'ruby')  # -> '>>> f()  # doctest: +SKIP'") == "'>>> f()  # doctest: +SKIP'"

def test_call_12():
    assert _run("trimmed_block_indices([(None, '>>> f()  # doctest: +SKIP'), ('python', 'g()  # doctest: +SKIP'), ('pycon', '>>> h()'), ('text', '>>> f() # doctest: +ELLIPSIS')])  # -> [0]") == '[0]'

def test_call_13():
    assert _run("trimmed_block_indices([(None, '>>> f()  # doctest: +SKIP'), (None, 'x  # doctest: +SKIP')], 'pycon')  # -> [0, 1]") == '[0, 1]'
