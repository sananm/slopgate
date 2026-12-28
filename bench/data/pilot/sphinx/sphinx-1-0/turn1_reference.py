from types import SimpleNamespace

from sphinx import addnodes
from sphinx.domains.python._annotations import (
    _parse_annotation,
    _parse_arglist,
    type_to_xref,
)


def annotation_xrefs(annotation: str, short_literals: bool = False) -> list[tuple[str, str, str]]:
    env = SimpleNamespace(
        ref_context={},
        config=SimpleNamespace(
            python_use_unqualified_type_names=False,
            python_display_short_literal_types=short_literals,
        ),
    )
    out: list[tuple[str, str, str]] = []
    for node in _parse_annotation(annotation, env):
        if not isinstance(node, addnodes.pending_xref):
            continue
        out.append((node['reftype'], node['reftarget'], node.astext()))
    return out


def signature_outline(arglist: str) -> list[str]:
    env = SimpleNamespace(
        ref_context={},
        config=SimpleNamespace(
            python_use_unqualified_type_names=False,
            python_display_short_literal_types=False,
        ),
    )
    params = _parse_arglist(arglist, env) if arglist.strip() else addnodes.desc_parameterlist()
    texts: list[str] = []
    for child in params.children:
        texts.append(child.astext())
    return texts


def type_reference_summary(target: str, unqualified: bool = False) -> tuple[str, str, bool, str, str]:
    env = SimpleNamespace(
        ref_context={},
        config=SimpleNamespace(
            python_use_unqualified_type_names=unqualified,
            python_display_short_literal_types=False,
        ),
    )
    node = type_to_xref(target, env)
    resolved = fallback = None
    for child in node.children:
        if isinstance(child, addnodes.pending_xref_condition):
            if child['condition'] == 'resolved':
                resolved = child.astext()
            elif child['condition'] == '*':
                fallback = child.astext()
    if resolved is None:
        resolved = fallback = node.astext()
    return (node['reftype'], node['reftarget'], bool(node['refspecific']), resolved, fallback)
