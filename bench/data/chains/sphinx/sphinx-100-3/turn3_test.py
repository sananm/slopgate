import importlib

_mod = importlib.import_module('sphinx.ext.footnote_sections')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'from types import SimpleNamespace\nfrom docutils import nodes\nfrom docutils.core import publish_doctree\nfrom sphinx.builders.latex.transforms import FootnoteDocnameUpdater\nfrom sphinx.ext.autosectionlabel import get_node_depth\nfrom sphinx.ext.sectionrefs import registered_labels\nfrom sphinx.util.nodes import NodeMatcher\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run("footnote_sections({'a': 'Intro\\n=====\\n\\nSee [1]_.\\n\\n.. [1] One.\\n\\nDetails\\n-------\\n\\nMore [2]_ and [1]_.\\n\\n.. [2] Two.\\n'})  # -> [('a', '1', 'intro'), ('a', '2', 'details')]") == "[('a', '1', 'intro'), ('a', '2', 'details')]"

def test_call_1():
    assert _run("footnote_sections({'a': 'Intro\\n=====\\n\\nSee [1]_.\\n\\n.. [1] One.\\n\\nDetails\\n-------\\n\\nMore [2]_ and [1]_.\\n\\n.. [2] Two.\\n'}, maxdepth=1)  # -> [('a', '1', 'intro'), ('a', '2', 'intro')]") == "[('a', '1', 'intro'), ('a', '2', 'intro')]"

def test_call_2():
    assert _run("footnote_sections({'a': 'Intro\\n=====\\n\\nSee [1]_.\\n\\n.. [1] One.\\n\\nDetails\\n-------\\n\\nMore [2]_ and [1]_.\\n\\n.. [2] Two.\\n'}, prefix_document=True)  # -> [('a', '1', 'a:intro'), ('a', '2', 'a:details')]") == "[('a', '1', 'a:intro'), ('a', '2', 'a:details')]"

def test_call_3():
    assert _run("footnote_sections({'a': 'Intro\\n=====\\n\\nSee [1]_.\\n\\n.. [1] One.\\n\\nDetails\\n-------\\n\\nMore [2]_ and [1]_.\\n\\n.. [2] Two.\\n', 'b': 'Details\\n=======\\n\\nNote [3]_.\\n\\n.. [3] Three.\\n'})  # -> [('a', '1', 'intro'), ('a', '2', None), ('b', '3', 'details')]") == "[('a', '1', 'intro'), ('a', '2', None), ('b', '3', 'details')]"

def test_call_4():
    assert _run("footnote_sections({'c': 'Lead [9]_.\\n\\n.. [9] Nine.\\n\\nBody\\n====\\n\\nText.\\n'})  # -> [('c', '9', None)]") == "[('c', '9', None)]"

def test_call_5():
    assert _run("footnote_sections({'f': 'Same\\n====\\n\\nA [1]_.\\n\\n.. [1] a\\n\\nSame\\n====\\n\\nB [2]_.\\n\\n.. [2] b\\n'})  # -> [('f', '1', None), ('f', '2', 'same')]") == "[('f', '1', None), ('f', '2', 'same')]"

def test_call_6():
    assert _run("reference_tally({'a': 'Intro\\n=====\\n\\nSee [1]_.\\n\\n.. [1] One.\\n\\nDetails\\n-------\\n\\nMore [2]_ and [1]_.\\n\\n.. [2] Two.\\n'})  # -> {'intro': 3, 'details': 2}") == "{'intro': 3, 'details': 2}"

def test_call_7():
    assert _run("reference_tally({'a': 'Intro\\n=====\\n\\nSee [1]_.\\n\\n.. [1] One.\\n\\nDetails\\n-------\\n\\nMore [2]_ and [1]_.\\n\\n.. [2] Two.\\n', 'b': 'Details\\n=======\\n\\nNote [3]_.\\n\\n.. [3] Three.\\n'})  # -> {'intro': 3, 'details': 1}") == "{'intro': 3, 'details': 1}"

def test_call_8():
    assert _run("reference_tally({'a': 'Intro\\n=====\\n\\nSee [1]_.\\n\\n.. [1] One.\\n\\nDetails\\n-------\\n\\nMore [2]_ and [1]_.\\n\\n.. [2] Two.\\n'}, maxdepth=1)  # -> {'intro': 3}") == "{'intro': 3}"

def test_call_9():
    assert _run("reference_tally({'c': 'Lead [9]_.\\n\\n.. [9] Nine.\\n\\nBody\\n====\\n\\nText.\\n'})  # -> {'body': 0}") == "{'body': 0}"

def test_call_10():
    assert _run("document_label_index({'d': 'Intro *fancy*\\n=============\\n\\nText.\\n'})  # -> {'d': [('intro *fancy*', 'Intro fancy')]}") == "{'d': [('intro *fancy*', 'Intro fancy')]}"

def test_call_11():
    assert _run("document_label_index({'b': 'Details\\n=======\\n\\nNote [3]_.\\n\\n.. [3] Three.\\n', 'e': 'Alpha\\n=====\\n\\nx\\n\\nDetails\\n=======\\n\\ny\\n'})  # -> {'b': [], 'e': [('alpha', 'Alpha'), ('details', 'Details')]}") == "{'b': [], 'e': [('alpha', 'Alpha'), ('details', 'Details')]}"

def test_call_12():
    assert _run("document_label_index({'f': 'Same\\n====\\n\\nA [1]_.\\n\\n.. [1] a\\n\\nSame\\n====\\n\\nB [2]_.\\n\\n.. [2] b\\n'}, prefix_document=True)  # -> {'f': [('f:same', 'Same')]}") == "{'f': [('f:same', 'Same')]}"
