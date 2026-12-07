from inspect import Parameter
from types import SimpleNamespace

from sphinx.domains.python._annotations import (
    _parse_arglist,
    _parse_type_list,
    _TypeParameterListParser,
)
from sphinx.domains.python.signature_xrefs import annotation_xrefs


def type_param_specs(tp_list: str) -> list[tuple[str, str, str | None, str | None]]:
    if not tp_list.strip():
        return []
    parser = _TypeParameterListParser(tp_list)
    parser.parse()
    specs: list[tuple[str, str, str | None, str | None]] = []
    # parser stores (name, kind, default, annotation) -- note default before bound
    for name, kind, default, bound in parser.type_params:
        bound_text = None if bound is Parameter.empty else str(bound)
        default_text = None if default is Parameter.empty else str(default)
        specs.append((name, kind.name, bound_text, default_text))
    return specs


def bound_xrefs(tp_list: str, short_literals: bool = False) -> list[tuple[str, str, str, str]]:
    if not tp_list.strip():
        return []
    parser = _TypeParameterListParser(tp_list)
    parser.parse()
    out: list[tuple[str, str, str, str]] = []
    for name, _kind, _default, bound in parser.type_params:
        if bound is Parameter.empty:
            continue
        for reftype, target, text in annotation_xrefs(bound, short_literals):
            out.append((name, reftype, target, text))
    return out


def generic_signature_text(tp_list: str, arglist: str) -> str:
    env = SimpleNamespace(
        ref_context={},
        config=SimpleNamespace(
            python_use_unqualified_type_names=False,
            python_display_short_literal_types=False,
        ),
    )
    head = ''
    if tp_list.strip():
        tparams = _parse_type_list(tp_list, env)
        head = '[' + ', '.join(child.astext() for child in tparams.children) + ']'
    slots: list[str] = []
    if arglist.strip():
        params = _parse_arglist(arglist, env)
        slots = [child.astext() for child in params.children]
    return f"{head}({', '.join(slots)})"
