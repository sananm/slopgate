from __future__ import annotations

from types import SimpleNamespace

from docutils import nodes
from docutils.core import publish_doctree

from sphinx.builders.latex.nodes import footnotemark, footnotetext
from sphinx.builders.latex.transforms import (
    URI_SCHEMES,
    FootnoteDocnameUpdater,
    LaTeXFootnoteTransform,
    ShowUrlsTransform,
)
from sphinx.ext.sectionrefs import registered_labels
from sphinx.util.nodes import NodeMatcher


def expanded_urls(sources: dict[str, str]) -> list[tuple[str, str, str]]:
    result: list[tuple[str, str, str]] = []
    for docname, text in sources.items():
        doctree = publish_doctree(
            text,
            settings_overrides={'doctitle_xform': False, 'report_level': 5, 'halt_level': 5},
        )
        maker = ShowUrlsTransform(doctree)
        for node in list(doctree.findall(nodes.reference)):
            uri = node.get('refuri', '')
            if not uri.startswith(URI_SCHEMES):
                continue
            uri = uri.removeprefix('mailto:')
            if node.astext() == uri:
                continue
            footnote, _ref = maker.create_footnote(uri, docname)
            result.append((footnote['docname'], node.astext(), footnote[1].astext()))
    return result


def footnote_numbering(sources: dict[str, str]) -> dict[str, list[tuple[str, str]]]:
    numbering: dict[str, list[tuple[str, str]]] = {}
    for docname, text in sources.items():
        doctree = publish_doctree(
            text,
            settings_overrides={'doctitle_xform': False, 'report_level': 5, 'halt_level': 5},
        )
        doctree.settings.env = SimpleNamespace(
            current_document=SimpleNamespace(docname=docname)
        )
        FootnoteDocnameUpdater(doctree).apply()
        maker = ShowUrlsTransform(doctree)
        settings = doctree.settings
        id_prefix = settings.id_prefix
        settings.id_prefix = 'show_urls'
        expanded = False
        try:
            for node in list(doctree.findall(nodes.reference)):
                uri = node.get('refuri', '')
                if not uri.startswith(URI_SCHEMES):
                    continue
                uri = uri.removeprefix('mailto:')
                if node.astext() == uri:
                    continue
                index = node.parent.index(node)
                footnote, ref = maker.create_footnote(uri, docname)
                node.parent.insert(index + 1, footnote)
                node.parent.insert(index + 2, ref)
                expanded = True
            if expanded:
                maker.renumber_footnotes()
        finally:
            settings.id_prefix = id_prefix
        numbering[docname] = [
            (fn[0].astext(), fn[1].astext())
            for fn in NodeMatcher(nodes.footnote).findall(doctree)
        ]
    return numbering


def url_footnote_layout(
    sources: dict[str, str], prefix_document: bool = False, maxdepth: int = 0
) -> list[tuple[str, str, str, str | None]]:
    labels = registered_labels(sources, prefix_document, maxdepth)
    owner = {(doc, lid): name for name, (doc, lid, _sect) in labels.items()}
    layout: list[tuple[str, str, str, str | None]] = []
    for docname, text in sources.items():
        doctree = publish_doctree(
            text,
            settings_overrides={'doctitle_xform': False, 'report_level': 5, 'halt_level': 5},
        )
        doctree.settings.env = SimpleNamespace(
            current_document=SimpleNamespace(docname=docname)
        )
        FootnoteDocnameUpdater(doctree).apply()
        maker = ShowUrlsTransform(doctree)
        settings = doctree.settings
        id_prefix = settings.id_prefix
        settings.id_prefix = 'show_urls'
        expanded = False
        try:
            for node in list(doctree.findall(nodes.reference)):
                uri = node.get('refuri', '')
                if not uri.startswith(URI_SCHEMES):
                    continue
                uri = uri.removeprefix('mailto:')
                if node.astext() == uri:
                    continue
                index = node.parent.index(node)
                footnote, ref = maker.create_footnote(uri, docname)
                node.parent.insert(index + 1, footnote)
                node.parent.insert(index + 2, ref)
                expanded = True
            if expanded:
                maker.renumber_footnotes()
        finally:
            settings.id_prefix = id_prefix
        LaTeXFootnoteTransform(doctree).run()
        matcher = NodeMatcher(nodes.footnote, footnotemark, footnotetext)
        for node in matcher.findall(doctree):
            if isinstance(node, footnotemark):
                number = node.astext()
            else:
                number = node[0].astext()
            home = node.parent
            while home is not None and not isinstance(home, nodes.section):
                home = home.parent
            label = None if home is None else owner.get((docname, home['ids'][0]))
            layout.append((docname, type(node).__name__, number, label))
    return layout
