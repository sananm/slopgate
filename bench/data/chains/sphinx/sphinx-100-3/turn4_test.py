import importlib

_mod = importlib.import_module('sphinx.ext.latex_footnotes')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'from types import SimpleNamespace\nfrom docutils import nodes\nfrom docutils.core import publish_doctree\nfrom sphinx import addnodes\nfrom sphinx.builders.latex.nodes import footnotemark, footnotetext\nfrom sphinx.builders.latex.transforms import FootnoteDocnameUpdater, LaTeXFootnoteTransform, ShowUrlsTransform\nfrom sphinx.ext.sectionrefs import registered_labels\nfrom sphinx.util.nodes import NodeMatcher\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run("footnote_layout({'a': 'Intro\\n=====\\n\\nSee [1]_ and [2]_ then [1]_.\\n\\n.. [1] first\\n.. [2] second\\n.. [3] unused\\n'})  # -> [('a', 'footnote', '1', 'intro'), ('a', 'footnote', '2', 'intro'), ('a', 'footnotemark', '1', 'intro')]") == "[('a', 'footnote', '1', 'intro'), ('a', 'footnote', '2', 'intro'), ('a', 'footnotemark', '1', 'intro')]"

def test_call_1():
    assert _run("footnote_layout({'b': 'Guide\\n=====\\n\\nSetup [1]_\\n----------\\n\\nRun it [1]_.\\n\\n.. [1] note\\n'})  # -> [('b', 'footnotemark', '1', 'setup [1]_'), ('b', 'footnotetext', '1', 'setup [1]_'), ('b', 'footnotemark', '1', 'setup [1]_')]") == "[('b', 'footnotemark', '1', 'setup [1]_'), ('b', 'footnotetext', '1', 'setup [1]_'), ('b', 'footnotemark', '1', 'setup [1]_')]"

def test_call_2():
    assert _run("footnote_layout({'b': 'Guide\\n=====\\n\\nSetup [1]_\\n----------\\n\\nRun it [1]_.\\n\\n.. [1] note\\n'}, True)  # -> [('b', 'footnotemark', '1', 'b:setup [1]_'), ('b', 'footnotetext', '1', 'b:setup [1]_'), ('b', 'footnotemark', '1', 'b:setup [1]_')]") == "[('b', 'footnotemark', '1', 'b:setup [1]_'), ('b', 'footnotetext', '1', 'b:setup [1]_'), ('b', 'footnotemark', '1', 'b:setup [1]_')]"

def test_call_3():
    assert _run("footnote_layout({'b': 'Guide\\n=====\\n\\nSetup [1]_\\n----------\\n\\nRun it [1]_.\\n\\n.. [1] note\\n'}, False, 1)  # -> [('b', 'footnotemark', '1', None), ('b', 'footnotetext', '1', None), ('b', 'footnotemark', '1', None)]") == "[('b', 'footnotemark', '1', None), ('b', 'footnotetext', '1', None), ('b', 'footnotemark', '1', None)]"

def test_call_4():
    assert _run("footnote_layout({'d': 'Text [1]_.\\n\\n.. [1] one cites [2]_\\n.. [2] two\\n'})  # -> [('d', 'footnote', '1', None), ('d', 'footnotemark', '2', None), ('d', 'footnotetext', '2', None)]") == "[('d', 'footnote', '1', None), ('d', 'footnotemark', '2', None), ('d', 'footnotetext', '2', None)]"

def test_call_5():
    assert _run("footnote_layout({'a': 'Intro\\n=====\\n\\nSee [1]_.\\n\\n.. [1] first\\n', 'x': 'Intro\\n=====\\n\\nSee [1]_.\\n\\n.. [1] first\\n'})  # -> [('a', 'footnote', '1', None), ('x', 'footnote', '1', 'intro')]") == "[('a', 'footnote', '1', None), ('x', 'footnote', '1', 'intro')]"

def test_call_6():
    assert _run('footnote_layout({})  # -> []') == '[]'

def test_call_7():
    assert _run("dropped_footnotes({'a': 'Intro\\n=====\\n\\nSee [1]_ and [2]_ then [1]_.\\n\\n.. [1] first\\n.. [2] second\\n.. [3] unused\\n', 'd': 'Text [1]_.\\n\\n.. [1] one cites [2]_\\n.. [2] two\\n'})  # -> {'a': ['3'], 'd': []}") == "{'a': ['3'], 'd': []}"

def test_call_8():
    assert _run("dropped_footnotes({'c': 'Text [1]_.\\n\\n.. [1] one\\n.. [2] two cites [3]_\\n.. [3] three\\n'})  # -> {'c': ['2', '3']}") == "{'c': ['2', '3']}"

def test_call_9():
    assert _run("dropped_footnotes({'b': 'Guide\\n=====\\n\\nSetup [1]_\\n----------\\n\\nRun it [1]_.\\n\\n.. [1] note\\n', 'e': 'Empty.\\n'})  # -> {'b': [], 'e': []}") == "{'b': [], 'e': []}"

def test_call_10():
    assert _run("assembled_footnote_owners({'index': 'Home [1]_.\\n\\n.. [1] home note\\n', 'ch1': 'Ch [1]_ and [1]_.\\n\\n.. [1] chapter note\\n'}, 'index')  # -> [('index', 'footnote', '1'), ('ch1', 'footnote', '1'), ('ch1', 'footnotemark', '1')]") == "[('index', 'footnote', '1'), ('ch1', 'footnote', '1'), ('ch1', 'footnotemark', '1')]"

def test_call_11():
    assert _run("assembled_footnote_owners({'ch1': 'Ch [1]_ and [1]_.\\n\\n.. [1] chapter note\\n', 'index': 'Home [1]_.\\n\\n.. [1] home note\\n'}, 'index')  # -> [('index', 'footnote', '1'), ('ch1', 'footnote', '1'), ('ch1', 'footnotemark', '1')]") == "[('index', 'footnote', '1'), ('ch1', 'footnote', '1'), ('ch1', 'footnotemark', '1')]"

def test_call_12():
    assert _run("assembled_footnote_owners({'index': 'Home.\\n', 'b': 'Guide\\n=====\\n\\nSetup [1]_\\n----------\\n\\nRun it [1]_.\\n\\n.. [1] note\\n'}, 'index')  # -> [('b', 'footnotemark', '1'), ('b', 'footnotetext', '1'), ('b', 'footnotemark', '1')]") == "[('b', 'footnotemark', '1'), ('b', 'footnotetext', '1'), ('b', 'footnotemark', '1')]"
