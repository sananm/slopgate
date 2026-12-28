import importlib

_mod = importlib.import_module('sphinx.transforms.post_transforms.merged_highlight_preview')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'import sys\nfrom docutils import nodes\nfrom docutils.utils import new_document\nfrom sphinx import addnodes\nfrom sphinx.transforms.post_transforms.code import HighlightLanguageVisitor\nfrom sphinx.transforms.post_transforms.code_block_preview import trimmed_console_text\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run("merged_block_highlighting([('block', None, 'x = 1')])  # -> [('default', False, False)]") == "[('default', False, False)]"

def test_call_1():
    assert _run('merged_block_highlighting([])  # -> []') == '[]'

def test_call_2():
    assert _run("merged_block_highlighting([('highlight', 'python3', 3, False), ('block', None, 'a\\nb'), ('block', None, 'a\\nb\\nc'), ('block', 'c', 'x\\ny\\nz')])  # -> [('python3', False, False), ('python3', False, True), ('c', False, True)]") == "[('python3', False, False), ('python3', False, True), ('c', False, True)]"

def test_call_3():
    assert _run("merged_block_highlighting([('highlight', 'ruby', 1, True), ('file',), ('block', None, 'p'), ('highlight', 'perl', 1, False), ('block', None, 'q'), ('end',), ('block', None, 'r')], 'python')  # -> [('python', False, False), ('perl', False, True), ('ruby', True, True)]") == "[('python', False, False), ('perl', False, True), ('ruby', True, True)]"

def test_call_4():
    assert _run("pending_highlight_settings([])  # -> [('default', False, None)]") == "[('default', False, None)]"

def test_call_5():
    assert _run("pending_highlight_settings([('highlight', 'rst', 5, False), ('file',), ('file',), ('highlight', 'c', 2, True)], 'python3')  # -> [('rst', False, 5), ('python3', False, None), ('python3', False, None)][:0] or [('rst', False, 5), ('python3', False, None), ('c', True, 2)]") == "[('rst', False, 5), ('python3', False, None), ('c', True, 2)]"

def test_call_6():
    assert _run("pending_highlight_settings([('file',), ('highlight', 'c', 2, False), ('end',), ('end',)], 'none')  # -> [('none', False, None)]") == "[('none', False, None)]"

def test_call_7():
    assert _run("pending_highlight_settings([('highlight', 'sh', 3, False), ('highlight', 'bash', 4, True), ('block', None, 'echo')])  # -> [('bash', True, 4)]") == "[('bash', True, 4)]"

def test_call_8():
    assert _run("trimmed_merged_blocks([('block', None, '>>> f()  # doctest: +SKIP\\n1')])  # -> [(0, '>>> f()\\n1')]") == "[(0, '>>> f()\\n1')]"

def test_call_9():
    assert _run("trimmed_merged_blocks([('highlight', 'text', 10, False), ('block', None, '>>> 1 # doctest: +ELLIPSIS'), ('file',), ('block', None, '>>> 2 # doctest: +ELLIPSIS'), ('end',), ('block', 'pycon', '>>> x\\n<BLANKLINE>')])  # -> [(1, '>>> 2'), (2, '>>> x\\n')]") == "[(1, '>>> 2'), (2, '>>> x\\n')]"

def test_call_10():
    assert _run("trimmed_merged_blocks([('block', None, '>>> 1 # doctest: +SKIP')], trim_doctest_flags=False)  # -> []") == '[]'

def test_call_11():
    assert _run("trimmed_merged_blocks([('highlight', 'python3', 1, False), ('block', None, 'print(1)  # doctest: +SKIP'), ('block', None, '>>> 3  # doctest: +SKIP')], 'none')  # -> [(1, '>>> 3')]") == "[(1, '>>> 3')]"

def test_call_12():
    assert _run("trimmed_merged_blocks([('block', None, '>>> 1  # doctest: +SKIP')], 'none')  # -> []") == '[]'
