from __future__ import annotations

from types import SimpleNamespace

from docutils import nodes
from docutils.core import publish_doctree

from sphinx.builders.latex.transforms import FootnoteDocnameUpdater
from sphinx.ext.autosectionlabel import get_node_depth
from sphinx.ext.sectionrefs import registered_labels
from sphinx.util.nodes import NodeMatcher


def footnote_sections(
    sources: dict[str, str], prefix_document: bool = False, maxdepth: int = 0
) -> list[tuple[str, str, str | None]]:
    labels = registered_labels(sources, prefix_document, maxdepth)
    owner = {(doc, lid): name for name, (doc, lid, _sect) in labels.items()}
    result: list[tuple[str, str, str | None]] = []
    for docname, text in sources.items():
        doctree = publish_doctree(
            text,
            settings_overrides={'doctitle_xform': False, 'report_level': 5, 'halt_level': 5},
        )
        doctree.settings.env = SimpleNamespace(
            current_document=SimpleNamespace(docname=docname)
        )
        FootnoteDocnameUpdater(doctree).apply()
        for footnote in NodeMatcher(nodes.footnote).findall(doctree):
            home = footnote.parent
            while home is not None:
                if isinstance(home, nodes.section) and not (
                    maxdepth and get_node_depth(home) >= maxdepth
                ):
                    break
                home = home.parent
            label = None
            if home is not None:
                label = owner.get((footnote['docname'], home['ids'][0]))
            result.append((footnote['docname'], footnote[0].astext(), label))
    return result


def reference_tally(
    sources: dict[str, str], prefix_document: bool = False, maxdepth: int = 0
) -> dict[str, int]:
    labels = registered_labels(sources, prefix_document, maxdepth)
    counts: dict[tuple[str, str], int] = {}
    for docname, text in sources.items():
        doctree = publish_doctree(
            text,
            settings_overrides={'doctitle_xform': False, 'report_level': 5, 'halt_level': 5},
        )
        doctree.settings.env = SimpleNamespace(
            current_document=SimpleNamespace(docname=docname)
        )
        FootnoteDocnameUpdater(doctree).apply()
        for ref in NodeMatcher(nodes.footnote_reference).findall(doctree):
            ancestor = ref.parent
            while ancestor is not None:
                if isinstance(ancestor, nodes.section):
                    key = (ref['docname'], ancestor['ids'][0])
                    counts[key] = counts.get(key, 0) + 1
                ancestor = ancestor.parent
    return {
        name: counts.get((doc, lid), 0) for name, (doc, lid, _sect) in labels.items()
    }


def document_label_index(
    sources: dict[str, str], prefix_document: bool = False, maxdepth: int = 0
) -> dict[str, list[tuple[str, str]]]:
    labels = registered_labels(sources, prefix_document, maxdepth)
    owner = {(doc, lid): (name, sect) for name, (doc, lid, sect) in labels.items()}
    index: dict[str, list[tuple[str, str]]] = {}
    for docname, text in sources.items():
        doctree = publish_doctree(
            text,
            settings_overrides={'doctitle_xform': False, 'report_level': 5, 'halt_level': 5},
        )
        owned: list[tuple[str, str]] = []
        for section in NodeMatcher(nodes.section).findall(doctree):
            entry = owner.get((docname, section['ids'][0]))
            if entry is not None:
                owned.append(entry)
        index[docname] = owned
    return index
