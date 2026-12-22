import importlib

_mod = importlib.import_module('sphinx.ext.url_footnotes')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'from types import SimpleNamespace\nfrom docutils import nodes\nfrom docutils.core import publish_doctree\nfrom sphinx.builders.latex.nodes import footnotemark, footnotetext\nfrom sphinx.builders.latex.transforms import URI_SCHEMES, FootnoteDocnameUpdater, LaTeXFootnoteTransform, ShowUrlsTransform\nfrom sphinx.ext.sectionrefs import registered_labels\nfrom sphinx.util.nodes import NodeMatcher\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run("expanded_urls({'index': 'See `Sphinx <https://www.sphinx-doc.org/>`_ for details.\\n'}) == [('index', 'Sphinx', 'https://www.sphinx-doc.org/')]") == 'True'

def test_call_1():
    assert _run("expanded_urls({'a': 'Visit https://example.org/ or mail me@example.com now.\\n'}) == []") == 'True'

def test_call_2():
    assert _run("expanded_urls({'b': 'Ask `the team <mailto:team@example.com>`_ or see `docs <guide.html>`_ and `FTP <ftp://ftp.example.org/pub>`_.\\n'}) == [('b', 'the team', 'team@example.com'), ('b', 'FTP', 'ftp://ftp.example.org/pub')]") == 'True'

def test_call_3():
    assert _run("expanded_urls({'x': 'https://a.org/\\n', 'c': '`team@example.com <mailto:team@example.com>`_ and `Team <mailto:team@example.com>`_\\n'}) == [('c', 'Team', 'team@example.com')]") == 'True'

def test_call_4():
    assert _run("footnote_numbering({'index': 'Read `docs <https://a.example/>`_ [1]_ and [#]_.\\n\\n.. [1] Manual.\\n\\n.. [#] Auto.\\n'}) == {'index': [('2', 'https://a.example/'), ('1', 'Manual.'), ('3', 'Auto.')]}") == 'True'

def test_call_5():
    assert _run("footnote_numbering({'plain': 'Note [*]_ and https://x.org/\\n\\n.. [*] Starred.\\n'}) == {'plain': [('*', 'Starred.')]}") == 'True'

def test_call_6():
    assert _run("footnote_numbering({'sym': 'Note [*]_ and `X <https://x.org/>`_.\\n\\n.. [*] Starred.\\n'}) == {'sym': [('1', 'https://x.org/'), ('2', 'Starred.')]}") == 'True'

def test_call_7():
    assert _run("footnote_numbering({'a': 'Nothing here.\\n', 'b': '`L <http://l.org>`_ [#]_\\n\\n.. [#] One.\\n'}) == {'a': [], 'b': [('1', 'http://l.org'), ('2', 'One.')]}") == 'True'

def test_call_8():
    assert _run("url_footnote_layout({'guide': 'Intro\\n=====\\n\\nSee `Sphinx <https://sphinx-doc.org/>`_.\\n\\nLinks `here <https://b.example/>`_\\n----------------------------------------\\n\\nText.\\n'}) == [('guide', 'footnote', '1', 'intro'), ('guide', 'footnotemark', '2', 'links `here <https://b.example/>`_'), ('guide', 'footnotetext', '2', 'links `here <https://b.example/>`_')]") == 'True'

def test_call_9():
    assert _run("url_footnote_layout({'guide': 'Intro\\n=====\\n\\nSee `Sphinx <https://sphinx-doc.org/>`_.\\n\\nLinks `here <https://b.example/>`_\\n----------------------------------------\\n\\nText.\\n'}, prefix_document=True, maxdepth=1) == [('guide', 'footnote', '1', 'guide:intro'), ('guide', 'footnotemark', '2', None), ('guide', 'footnotetext', '2', None)]") == 'True'

def test_call_10():
    assert _run("url_footnote_layout({'a': 'Top `T <https://t.org/>`_ [#]_.\\n\\n.. [#] Aside.\\n'}) == [('a', 'footnote', '1', None), ('a', 'footnote', '2', None)]") == 'True'

def test_call_11():
    assert _run("url_footnote_layout({'a': 'Setup\\n=====\\n\\n`A <https://a.org/>`_\\n', 'b': 'Setup\\n=====\\n\\n`B <https://b.org/>`_\\n'}) == [('a', 'footnote', '1', None), ('b', 'footnote', '1', 'setup')]") == 'True'
