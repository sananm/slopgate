from __future__ import annotations

from docutils import nodes
from docutils.core import publish_doctree

from sphinx.ext.autosectionlabel import get_node_depth
from sphinx.util.nodes import NodeMatcher, clean_astext


def label_outline(source: str, maxdepth: int = 0) -> list[tuple[int, str]]:
    doctree = publish_doctree(
        source,
        settings_overrides={'doctitle_xform': False, 'report_level': 5, 'halt_level': 5},
    )
    outline: list[tuple[int, str]] = []
    for section in NodeMatcher(nodes.section).findall(doctree):
        depth = get_node_depth(section)
        if maxdepth and depth >= maxdepth:
            continue
        title = section[0]
        outline.append((depth, clean_astext(title)))
    return outline


def section_label_names(
    source: str, docname: str, prefix_document: bool = False, maxdepth: int = 0
) -> list[str]:
    doctree = publish_doctree(
        source,
        settings_overrides={'doctitle_xform': False, 'report_level': 5, 'halt_level': 5},
    )
    names: list[str] = []
    for section in NodeMatcher(nodes.section).findall(doctree):
        if maxdepth and get_node_depth(section) >= maxdepth:
            continue
        title = section[0]
        ref_name = getattr(title, 'rawsource', title.astext())
        if prefix_document:
            names.append(nodes.fully_normalize_name(docname + ':' + ref_name))
        else:
            names.append(nodes.fully_normalize_name(ref_name))
    return names


def colliding_labels(
    sources: dict[str, str], prefix_document: bool = False, maxdepth: int = 0
) -> dict[str, list[str]]:
    seen: dict[str, list[str]] = {}
    for docname, text in sources.items():
        doctree = publish_doctree(
            text,
            settings_overrides={'doctitle_xform': False, 'report_level': 5, 'halt_level': 5},
        )
        for section in NodeMatcher(nodes.section).findall(doctree):
            if maxdepth and get_node_depth(section) >= maxdepth:
                continue
            title = section[0]
            ref_name = getattr(title, 'rawsource', title.astext())
            if prefix_document:
                name = nodes.fully_normalize_name(docname + ':' + ref_name)
            else:
                name = nodes.fully_normalize_name(ref_name)
            seen.setdefault(name, []).append(docname)
    return {name: docs for name, docs in seen.items() if len(docs) > 1}
