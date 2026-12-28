from __future__ import annotations

from types import SimpleNamespace

from docutils import nodes
from docutils.utils import new_document

from sphinx import addnodes
from sphinx.transforms.post_transforms.code import (
    HighlightLanguageVisitor,
    TrimDoctestFlagsTransform,
)


def assign_highlighting(blocks, default_language='default', highlight=None):
    document = new_document('<highlighting>')
    if highlight is not None:
        lang, threshold = highlight
        document += addnodes.highlightlang(
            lang=lang, force=False, linenothreshold=threshold
        )
    literal_nodes = []
    for language, source in blocks:
        node = nodes.literal_block(source, source)
        if language is not None:
            node['language'] = language
        document += node
        literal_nodes.append(node)
    # walkabout dispatches visit_document first, which pushes the default setting
    document.walkabout(HighlightLanguageVisitor(document, default_language))
    return [(node['language'], bool(node['linenos'])) for node in literal_nodes]


def trimmed_console_text(source, language='default', trim_flags=None, trim_doctest_flags=True):
    node = nodes.literal_block(source, source, language=language)
    if trim_flags is not None:
        node['trim_flags'] = trim_flags
    if not TrimDoctestFlagsTransform.is_pyconsole(node):
        return node.astext()
    fake_transform = SimpleNamespace(
        config=SimpleNamespace(trim_doctest_flags=trim_doctest_flags)
    )
    TrimDoctestFlagsTransform.strip_doctest_flags(fake_transform, node)
    return node.astext()


def trimmed_block_indices(blocks, default_language='default'):
    document = new_document('<trimming>')
    literal_nodes = []
    for language, source in blocks:
        node = nodes.literal_block(source, source)
        if language is not None:
            node['language'] = language
        document += node
        literal_nodes.append(node)
    # language assignment runs before trimming (priority + 1)
    document.walkabout(HighlightLanguageVisitor(document, default_language))
    fake_transform = SimpleNamespace(config=SimpleNamespace(trim_doctest_flags=True))
    changed = []
    for index, node in enumerate(literal_nodes):
        before = node.astext()
        if TrimDoctestFlagsTransform.is_pyconsole(node):
            TrimDoctestFlagsTransform.strip_doctest_flags(fake_transform, node)
        if node.astext() != before:
            changed.append(index)
    return changed
