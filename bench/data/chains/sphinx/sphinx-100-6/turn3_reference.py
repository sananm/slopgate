from __future__ import annotations

import sys

from docutils.utils import new_document

from sphinx import addnodes
from sphinx.transforms.post_transforms.code import HighlightLanguageVisitor
from sphinx.transforms.post_transforms.merged_highlight_preview import (
    pending_highlight_settings,
)


def stack_after_premature_close(events, default_language='default'):
    document = new_document('<premature>')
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
    # depart_document blindly pops the innermost entry, which is the still-open
    # file's setting rather than the document-level one.
    visitor.depart_document(document)
    return [
        (s.language, bool(s.force),
         None if s.lineno_threshold == sys.maxsize else s.lineno_threshold)
        for s in visitor.settings
    ]


def line_number_cutoffs(events, default_language='default'):
    cutoffs = []
    for position, event in enumerate(events):
        if event[0] != 'block':
            continue
        settings = pending_highlight_settings(events[:position], default_language)
        threshold = settings[-1][2]
        if threshold is None:
            cutoffs.append(None)
        else:
            # visitor: linenos = text.count('\n') >= lineno_threshold - 1
            cutoffs.append(max(threshold - 1, 0))
    return cutoffs


def unforced_explicit_blocks(events, default_language='default'):
    result = []
    index = 0
    for position, event in enumerate(events):
        if event[0] != 'block':
            continue
        language = event[1]
        _, force, _ = pending_highlight_settings(events[:position], default_language)[-1]
        # the visitor only copies language+force onto blocks without a language
        if language is not None and force:
            result.append((index, language))
        index += 1
    return result
