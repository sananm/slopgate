from __future__ import annotations

from docutils import nodes
from docutils.utils import new_document

from sphinx import addnodes
from sphinx.transforms.post_transforms.code import HighlightLanguageVisitor
from sphinx.transforms.post_transforms.highlight_stack_diagnostics import (
    stack_after_premature_close,
)


def departure_handlers(events, default_language='default'):
    document = new_document('<departures>')
    stack = [document]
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
            node = nodes.literal_block(source, source)  # '' source -> no Text child
            if language is not None:
                node['language'] = language
            stack[-1] += node
    visitor = HighlightLanguageVisitor(document, default_language)
    trace = []

    def recording_departure(node):
        # mirrors docutils NodeVisitor.dispatch_departure lookup
        name = node.__class__.__name__
        handler = getattr(visitor, f'depart_{name}', visitor.unknown_departure)
        trace.append((name, handler.__name__))
        handler(node)

    visitor.dispatch_departure = recording_departure
    document.walkabout(visitor)
    return trace


def settings_depth_trace(events, default_language='default'):
    document = new_document('<depth>')
    visitor = HighlightLanguageVisitor(document, default_language)
    visitor.visit_document(document)
    open_files = []
    depths = []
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
            node = addnodes.highlightlang(lang=lang, force=force, linenothreshold=threshold)
            visitor.visit_highlightlang(node)
            # no depart_highlightlang: docutils falls back to unknown_departure
            visitor.unknown_departure(node)
        else:
            _, language, source = event
            node = nodes.literal_block(source, source)
            if language is not None:
                node['language'] = language
            visitor.visit_literal_block(node)
            visitor.unknown_departure(node)
        depths.append(len(visitor.settings))
    depths.append(len(stack_after_premature_close(events, default_language)))
    return depths


def surviving_highlight_events(events, default_language='default'):
    # one slot per live settings entry; start_of_file pushes a fresh default,
    # highlightlang overwrites the innermost entry
    frames = [None]
    for position, event in enumerate(events):
        kind = event[0]
        if kind == 'file':
            frames.append(None)
        elif kind == 'end':
            if len(frames) > 1:
                frames.pop()
        elif kind == 'highlight':
            frames[-1] = position
    # depart_document pops the innermost entry, so only the outer ones remain
    remaining = stack_after_premature_close(events, default_language)
    survivors = [index for index in frames[:len(remaining)] if index is not None]
    return sorted(survivors)
