import importlib

_mod = importlib.import_module('sphinx.transforms.post_transforms.highlight_departure_trace')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'from docutils import nodes\nfrom docutils.utils import new_document\nfrom sphinx import addnodes\nfrom sphinx.transforms.post_transforms.code import HighlightLanguageVisitor\nfrom sphinx.transforms.post_transforms.highlight_stack_diagnostics import stack_after_premature_close\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run("departure_handlers([])  # -> [('document', 'depart_document')]") == "[('document', 'depart_document')]"

def test_call_1():
    assert _run("departure_handlers([('block', None, 'x')])  # -> [('Text', 'unknown_departure'), ('literal_block', 'unknown_departure'), ('document', 'depart_document')]") == "[('Text', 'unknown_departure'), ('literal_block', 'unknown_departure'), ('document', 'depart_document')]"

def test_call_2():
    assert _run("departure_handlers([('file',), ('highlight', 'python', 5, False), ('block', 'c', ''), ('end',), ('end',)])  # -> [('highlightlang', 'unknown_departure'), ('literal_block', 'unknown_departure'), ('start_of_file', 'depart_start_of_file'), ('document', 'depart_document')]") == "[('highlightlang', 'unknown_departure'), ('literal_block', 'unknown_departure'), ('start_of_file', 'depart_start_of_file'), ('document', 'depart_document')]"

def test_call_3():
    assert _run("departure_handlers([('file',), ('file',)])  # -> [('start_of_file', 'depart_start_of_file'), ('start_of_file', 'depart_start_of_file'), ('document', 'depart_document')]") == "[('start_of_file', 'depart_start_of_file'), ('start_of_file', 'depart_start_of_file'), ('document', 'depart_document')]"

def test_call_4():
    assert _run('settings_depth_trace([])  # -> [0]') == '[0]'

def test_call_5():
    assert _run("settings_depth_trace([('file',), ('highlight', 'python', 3, True), ('block', None, 'a\\nb'), ('end',), ('end',)])  # -> [2, 2, 2, 1, 1, 0]") == '[2, 2, 2, 1, 1, 0]'

def test_call_6():
    assert _run("settings_depth_trace([('file',), ('file',), ('end',), ('file',)])  # -> [2, 3, 2, 3, 2]") == '[2, 3, 2, 3, 2]'

def test_call_7():
    assert _run("settings_depth_trace([('block', 'rst', '')])  # -> [1, 0]") == '[1, 0]'

def test_call_8():
    assert _run('surviving_highlight_events([])  # -> []') == '[]'

def test_call_9():
    assert _run("surviving_highlight_events([('highlight', 'python', 10, False)])  # -> []") == '[]'

def test_call_10():
    assert _run("surviving_highlight_events([('highlight', 'python', 10, False), ('file',), ('highlight', 'c', 1, True)])  # -> [0]") == '[0]'

def test_call_11():
    assert _run("surviving_highlight_events([('highlight', 'python', 10, False), ('highlight', 'rst', 2, False), ('file',), ('file',), ('highlight', 'c', 1, True), ('end',), ('highlight', 'bash', 4, False), ('file',)])  # -> [1, 6]") == '[1, 6]'

def test_call_12():
    assert _run("surviving_highlight_events([('file',), ('highlight', 'c', 1, True), ('end',), ('file',)])  # -> []") == '[]'
