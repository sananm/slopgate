import importlib

_mod = importlib.import_module('sphinx.transforms.post_transforms.highlight_stack_census')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'from types import SimpleNamespace\nfrom docutils import nodes\nfrom docutils.utils import new_document\nfrom sphinx import addnodes\nfrom sphinx.transforms.post_transforms.code import HighlightLanguageTransform\nfrom sphinx.transforms.post_transforms.highlight_departure_trace import settings_depth_trace\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run('stack_depth_deltas([])  # -> [(0, -1)]') == '[(0, -1)]'

def test_call_1():
    assert _run("stack_depth_deltas([('file',), ('block', None, 'x'), ('end',)])  # -> [(0, 1), (2, -1), (3, -1)]") == '[(0, 1), (2, -1), (3, -1)]'

def test_call_2():
    assert _run("stack_depth_deltas([('end',), ('highlight', 'c', 3, False), ('file',), ('file',)])  # -> [(2, 1), (3, 1), (4, -1)]") == '[(2, 1), (3, 1), (4, -1)]'

def test_call_3():
    assert _run("stack_depth_deltas([('block', 'c', 'x'), ('highlight', 'c', 5, True)])  # -> [(2, -1)]") == '[(2, -1)]'

def test_call_4():
    assert _run('emptied_included_files([])  # -> []') == '[]'

def test_call_5():
    assert _run("emptied_included_files([('file',), ('highlight', 'python', 10, False), ('end',), ('file',), ('block', None, ''), ('end',)])  # -> [0]") == '[0]'

def test_call_6():
    assert _run("emptied_included_files([('file',), ('file',), ('highlight', 'c', 1, True), ('end',), ('end',), ('file',)])  # -> [1, 2]") == '[1, 2]'

def test_call_7():
    assert _run('block_settings_by_depth([])  # -> []') == '[]'

def test_call_8():
    assert _run("block_settings_by_depth([('block', None, 'a\\nb')])  # -> [(1, 'default', False)]") == "[(1, 'default', False)]"

def test_call_9():
    assert _run("block_settings_by_depth([('highlight', 'python', 2, False), ('file',), ('block', None, 'a\\nb'), ('end',), ('block', None, 'a\\nb')], 'none')  # -> [(2, 'none', False), (1, 'python', True)]") == "[(2, 'none', False), (1, 'python', True)]"

def test_call_10():
    assert _run("block_settings_by_depth([('file',), ('highlight', 'rust', 1, True), ('block', 'c', ''), ('block', None, '')])  # -> [(2, 'c', True), (2, 'rust', True)]") == "[(2, 'c', True), (2, 'rust', True)]"

def test_call_11():
    assert _run("block_settings_by_depth([('end',), ('end',), ('block', 'python', '')])  # -> [(1, 'python', False)]") == "[(1, 'python', False)]"
