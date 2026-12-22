from __future__ import annotations

import sys

from docutils import nodes
from docutils.utils import new_document

from sphinx import addnodes
from sphinx.transforms.post_transforms.code import HighlightLanguageVisitor
from sphinx.transforms.post_transforms.code_block_preview import trimmed_console_text


def merged_block_highlighting(events, default_language='default'):
    document = new_document('<merged>')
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
    # walkabout: visit_document pushes the default setting, start_of_file pushes
    # a fresh default and restores the outer one on departure, highlightlang
    # replaces the innermost setting, Text nodes fall through to unknown_visit.
    document.walkabout(HighlightLanguageVisitor(document, default_language))
    return [
        (node['language'], bool(node.get('force', False)), bool(node['linenos']))
        for node in blocks
    ]


def pending_highlight_settings(events, default_language='default'):
    document = new_document('<pending>')
    visitor = HighlightLanguageVisitor(document, default_language)
    visitor.visit_document(document)
    open_files = []
    for event in events:
        kind = event[0]
        if kind == 'file':
            container = addnodes.start_of_file(docname='included')
            visitor.visit_start_of_file(container)
            open_files.append(container)
        elif kind == 'end':
            if open_files:
                visitor.depart_start_of_file(open_files.pop())
        elif kind == 'highlight':
            _, lang, threshold, force = event
            visitor.visit_highlightlang(
                addnodes.highlightlang(lang=lang, force=force, linenothreshold=threshold)
            )
        else:
            _, language, source = event
            node = nodes.literal_block(source, source)
            visitor.unknown_visit(node.children[0])
            visitor.visit_literal_block(node)
    return [
        (s.language, bool(s.force),
         None if s.lineno_threshold == sys.maxsize else s.lineno_threshold)
        for s in visitor.settings
    ]


def trimmed_merged_blocks(events, default_language='default', trim_doctest_flags=True):
    assigned = merged_block_highlighting(events, default_language)
    sources = [event[2] for event in events if event[0] == 'block']
    changed = []
    for index, (assignment, source) in enumerate(zip(assigned, sources)):
        language = assignment[0]
        shown = trimmed_console_text(source, language, None, trim_doctest_flags)
        if shown != source:
            changed.append((index, shown))
    return changed
