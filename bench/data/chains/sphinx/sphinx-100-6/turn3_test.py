import importlib

_mod = importlib.import_module('sphinx.transforms.post_transforms.highlight_stack_diagnostics')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'import sys\nfrom docutils.utils import new_document\nfrom sphinx import addnodes\nfrom sphinx.transforms.post_transforms.code import HighlightLanguageVisitor\nfrom sphinx.transforms.post_transforms.merged_highlight_preview import pending_highlight_settings\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run('stack_after_premature_close([]) == []') == 'True'

def test_call_1():
    assert _run("stack_after_premature_close([('file',)]) == [('default', False, None)]") == 'True'

def test_call_2():
    assert _run("stack_after_premature_close([('highlight', 'python', 5, True), ('file',), ('highlight', 'c', 2, False)]) == [('python', True, 5)]") == 'True'

def test_call_3():
    assert _run("stack_after_premature_close([('file',), ('end',), ('end',)], 'rst') == []") == 'True'

def test_call_4():
    assert _run("stack_after_premature_close([('file',), ('file',)], 'none') == [('none', False, None), ('none', False, None)]") == 'True'

def test_call_5():
    assert _run("line_number_cutoffs([('block', None, 'x'), ('highlight', 'py', 10, False)]) == [None]") == 'True'

def test_call_6():
    assert _run("line_number_cutoffs([('highlight', 'python', 3, False), ('block', None, 'a'), ('file',), ('block', 'c', 'b'), ('end',), ('block', None, 'c')]) == [2, None, 2]") == 'True'

def test_call_7():
    assert _run("line_number_cutoffs([('highlight', 'python', 0, False), ('block', None, 'a'), ('highlight', 'python', 1, False), ('block', None, 'b')]) == [0, 0]") == 'True'

def test_call_8():
    assert _run('line_number_cutoffs([]) == []') == 'True'

def test_call_9():
    assert _run("unforced_explicit_blocks([('highlight', 'python', 5, True), ('block', None, 'a'), ('block', 'c', 'b'), ('file',), ('block', 'rst', 'c'), ('end',), ('block', 'js', 'd')]) == [(1, 'c'), (3, 'js')]") == 'True'

def test_call_10():
    assert _run("unforced_explicit_blocks([('block', 'c', 'x')]) == []") == 'True'

def test_call_11():
    assert _run("unforced_explicit_blocks([('file',), ('highlight', 'py', 2, True), ('end',), ('end',), ('block', 'py', 'x')]) == []") == 'True'

def test_call_12():
    assert _run("unforced_explicit_blocks([('file',), ('highlight', 'py', 2, True), ('block', 'c', 'x')]) == [(0, 'c')]") == 'True'
