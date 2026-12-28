from __future__ import annotations

from types import SimpleNamespace

from docutils import nodes
from docutils.utils import new_document

from sphinx import addnodes
from sphinx.transforms.post_transforms.code import HighlightLanguageTransform
from sphinx.transforms.post_transforms.highlight_departure_trace import (
    settings_depth_trace,
)


def stack_depth_deltas(events, default_language='default'):
    depths = settings_depth_trace(events, default_language)
    # visit_document pushes the document-level setting before any event runs
    previous = 1
    deltas = []
    for position, depth in enumerate(depths):
        if depth != previous:
            deltas.append((position, depth - previous))
        previous = depth
    return deltas


def emptied_included_files(events):
    document = new_document('<emptied>')
    stack = [document]
    containers = []
    for event in events:
        kind = event[0]
        if kind == 'file':
            container = addnodes.start_of_file(docname=f'included{len(containers)}')
            stack[-1] += container
            stack.append(container)
            containers.append(container)
        elif kind == 'end':
            if len(stack) > 1:
                stack.pop()
        elif kind == 'highlight':
            _, lang, threshold, force = event
            stack[-1] += addnodes.highlightlang(
                lang=lang, force=force, linenothreshold=threshold
            )
        else:
            _, language, source = event
            node = nodes.literal_block(source, source)
            if language is not None:
                node['language'] = language
            stack[-1] += node
    # SphinxTransform.config resolves via document.settings.env; supply it directly
    fake_transform = SimpleNamespace(
        document=document, config=SimpleNamespace(highlight_language='default')
    )
    # apply walks the tree and then detaches every highlightlang node
    HighlightLanguageTransform.apply(fake_transform)
    return [
        ordinal for ordinal, container in enumerate(containers)
        if len(container.children) == 0
    ]


def block_settings_by_depth(events, highlight_language='default'):
    document = new_document('<by-depth>')
    stack = [document]
    blocks = []
    for event in events:
        kind = event[0]
        if kind == 'file':
            container = addnodes.start_of_file(docname=f'included{len(stack)}')
            stack[-1] += container
            stack.append(container)
        elif kind == 'end':
            if len(stack) > 1:
                stack.pop()
        elif kind == 'highlight':
            _, lang, threshold, force = event
            stack[-1] += addnodes.highlightlang(
                lang=lang, force=force, linenothreshold=threshold
            )
        else:
            _, language, source = event
            node = nodes.literal_block(source, source)
            if language is not None:
                node['language'] = language
            stack[-1] += node
            blocks.append(node)
    fake_transform = SimpleNamespace(
        document=document,
        config=SimpleNamespace(highlight_language=highlight_language),
    )
    HighlightLanguageTransform.apply(fake_transform)
    depths = settings_depth_trace(events, highlight_language)
    result = []
    block_index = 0
    for position, event in enumerate(events):
        if event[0] != 'block':
            continue
        node = blocks[block_index]
        block_index += 1
        result.append((depths[position], node['language'], bool(node['linenos'])))
    return result
