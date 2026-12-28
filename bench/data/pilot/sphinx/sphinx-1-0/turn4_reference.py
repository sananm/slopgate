import token
from types import SimpleNamespace

from sphinx import addnodes
from sphinx.domains.python._annotations import (
    _pseudo_parse_arglist,
    _TypeParameterListParser,
)
from sphinx.domains.python.type_param_segments import constraint_breakdown


def optional_parameter_depths(arglist: str) -> list[tuple[str, int]]:
    env = SimpleNamespace(
        ref_context={},
        config=SimpleNamespace(
            python_use_unqualified_type_names=False,
            python_display_short_literal_types=False,
        ),
    )
    signode = addnodes.desc_signature('', '')
    _pseudo_parse_arglist(signode, arglist, env=env)
    out: list[tuple[str, int]] = []
    for param in signode.findall(addnodes.desc_parameter):
        depth = 0
        parent = param.parent
        while parent is not None:
            if isinstance(parent, addnodes.desc_optional):
                depth += 1
            parent = parent.parent
        out.append((param.astext(), depth))
    return out


def operator_spacing(expr: str) -> list[tuple[str, str]]:
    if not expr.strip():
        return []
    parser = _TypeParameterListParser(expr)
    seen: dict[str, str] = {}
    while (tok := parser.fetch_token()) is not None:
        if tok.kind != token.OP or tok.value in seen:
            continue
        rendered = parser._pformat_token(tok)
        if rendered == f' {tok.value} ':
            style = 'both'
        elif rendered == f'{tok.value} ':
            style = 'after'
        else:
            style = 'none'
        seen[tok.value] = style
    return list(seen.items())


def constraint_operator_report(tp_list: str) -> list[tuple[str, int, tuple[str, ...]]]:
    out: list[tuple[str, int, tuple[str, ...]]] = []
    for name, members, _targets in constraint_breakdown(tp_list):
        ops: list[str] = []
        for member in members:
            sub = _TypeParameterListParser(member)
            while (tok := sub.fetch_token()) is not None:
                if tok.kind != token.OP or tok.value in ops:
                    continue
                if sub._pformat_token(tok) == f' {tok.value} ':
                    ops.append(tok.value)
        out.append((name, len(members), tuple(ops)))
    return out
