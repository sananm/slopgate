from __future__ import annotations

from types import SimpleNamespace

from docutils import nodes
from docutils.core import publish_doctree

from sphinx import addnodes
from sphinx.builders.latex.nodes import footnotemark, footnotetext
from sphinx.builders.latex.transforms import (
    FootnoteDocnameUpdater,
    LaTeXFootnoteTransform,
    ShowUrlsTransform,
)
from sphinx.ext.sectionrefs import registered_labels
from sphinx.util.nodes import NodeMatcher


def footnote_layout(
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


def dropped_footnotes(sources: dict[str, str]) -> dict[str, list[str]]:
    dropped: dict[str, list[str]] = {}
    for docname, text in sources.items():
        doctree = publish_doctree(
            text,
            settings_overrides={'doctitle_xform': False, 'report_level': 5, 'halt_level': 5},
        )
        doctree.settings.env = SimpleNamespace(
            current_document=SimpleNamespace(docname=docname)
        )
        FootnoteDocnameUpdater(doctree).apply()
        defined = [
            (fn['ids'][0], fn[0].astext())
            for fn in NodeMatcher(nodes.footnote).findall(doctree)
        ]
        LaTeXFootnoteTransform(doctree).run()
        emitted: set[str] = set()
        for node in NodeMatcher(nodes.footnote, footnotetext).findall(doctree):
            emitted.update(node['ids'])
        dropped[docname] = [num for fid, num in defined if fid not in emitted]
    return dropped


def assembled_footnote_owners(
    sources: dict[str, str], master: str
) -> list[tuple[str, str, str]]:
    combined = None
    parts: list[tuple[str, nodes.document]] = []
    for docname, text in sources.items():
        doctree = publish_doctree(
            text,
            source_path=docname,
            settings_overrides={'doctitle_xform': False, 'report_level': 5, 'halt_level': 5},
        )
        doctree.settings.env = SimpleNamespace(
            current_document=SimpleNamespace(docname=docname)
        )
        FootnoteDocnameUpdater(doctree).apply()
        if docname == master:
            combined = doctree
        else:
            parts.append((docname, doctree))
    for docname, doctree in parts:
        wrapper = addnodes.start_of_file(docname=docname)
        wrapper.extend(list(doctree.children))
        combined.append(wrapper)
    combined.settings.env = SimpleNamespace(
        path2doc=lambda path: path if path in sources else None
    )
    LaTeXFootnoteTransform(combined).run()
    resolver = ShowUrlsTransform(combined)
    owners: list[tuple[str, str, str]] = []
    matcher = NodeMatcher(nodes.footnote, footnotemark, footnotetext)
    for node in matcher.findall(combined):
        if isinstance(node, footnotemark):
            number = node.astext()
        else:
            number = node[0].astext()
        owners.append((resolver.get_docname_for_node(node), type(node).__name__, number))
    return owners
