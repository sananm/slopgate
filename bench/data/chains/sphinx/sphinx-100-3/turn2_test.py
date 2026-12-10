import importlib

_mod = importlib.import_module('sphinx.ext.sectionrefs')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'from types import SimpleNamespace\nfrom docutils import nodes\nfrom docutils.core import publish_doctree\nfrom sphinx.ext.autosectionlabel import register_sections_as_label\nfrom sphinx.ext.sectionlabels import section_label_names\nfrom sphinx.util.nodes import split_explicit_title\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run("registered_labels({'a': 'Intro\\n=====\\n\\nText.\\n\\nUsage\\n-----\\n\\nMore.\\n'}) == {'intro': ('a', 'intro', 'Intro'), 'usage': ('a', 'usage', 'Usage')}") == 'True'

def test_call_1():
    assert _run("registered_labels({'b': 'Hello *World*\\n=============\\n\\nBody.\\n'}) == {'hello *world*': ('b', 'hello-world', 'Hello World')}") == 'True'

def test_call_2():
    assert _run("registered_labels({'a': 'Intro\\n=====\\n\\nText.\\n\\nUsage\\n-----\\n\\nMore.\\n'}, prefix_document=True, maxdepth=1) == {'a:intro': ('a', 'intro', 'Intro')}") == 'True'

def test_call_3():
    assert _run("registered_labels({'a': 'Intro\\n=====\\n\\nText.\\n\\nUsage\\n-----\\n\\nMore.\\n', 'c': 'Usage\\n=====\\n\\nOther.\\n'}) == {'intro': ('a', 'intro', 'Intro'), 'usage': ('c', 'usage', 'Usage')}") == 'True'

def test_call_4():
    assert _run('registered_labels({}) == {}') == 'True'

def test_call_5():
    assert _run("missing_ref_targets({'a': 'Intro\\n=====\\n\\nText.\\n\\nUsage\\n-----\\n\\nMore.\\n'}, ['Intro', 'Read <Usage>', 'nope', 'nope']) == ['nope']") == 'True'

def test_call_6():
    assert _run("missing_ref_targets({'a': 'Intro\\n=====\\n\\nText.\\n\\nUsage\\n-----\\n\\nMore.\\n'}, ['intro', 'a:Intro', 'See <a:usage>'], prefix_document=True) == ['intro']") == 'True'

def test_call_7():
    assert _run("missing_ref_targets({'a': 'Intro\\n=====\\n\\nText.\\n\\nUsage\\n-----\\n\\nMore.\\n'}, ['usage', 'intro'], maxdepth=1) == ['usage']") == 'True'

def test_call_8():
    assert _run("missing_ref_targets({'b': 'Hello *World*\\n=============\\n\\nBody.\\n'}, ['hello world', 'Hello *World*']) == ['hello world']") == 'True'

def test_call_9():
    assert _run("overridden_labels({'a': 'Intro\\n=====\\n\\nText.\\n\\nUsage\\n-----\\n\\nMore.\\n', 'c': 'Usage\\n=====\\n\\nOther.\\n'}) == [('usage', 'a', 'c')]") == 'True'

def test_call_10():
    assert _run("overridden_labels({'a': 'Intro\\n=====\\n\\nText.\\n\\nUsage\\n-----\\n\\nMore.\\n', 'c': 'Usage\\n=====\\n\\nOther.\\n'}, prefix_document=True) == []") == 'True'

def test_call_11():
    assert _run("overridden_labels({'a': 'Intro\\n=====\\n\\nText.\\n\\nUsage\\n-----\\n\\nMore.\\n', 'c': 'Usage\\n=====\\n\\nOther.\\n'}, maxdepth=1) == []") == 'True'

def test_call_12():
    assert _run("overridden_labels({'d': 'Alpha\\n=====\\n\\nNotes\\n-----\\n\\nBeta\\n====\\n\\nNotes\\n-----\\n'}) == [('notes', 'd', 'd')]") == 'True'

def test_call_13():
    assert _run("overridden_labels({'a': 'Intro\\n=====\\n\\nText.\\n\\nUsage\\n-----\\n\\nMore.\\n', 'c': 'Usage\\n=====\\n\\nOther.\\n', 'e': 'Intro\\n=====\\n\\nText.\\n\\nUsage\\n-----\\n\\nMore.\\n'}) == [('usage', 'a', 'c'), ('intro', 'a', 'e'), ('usage', 'c', 'e')]") == 'True'
