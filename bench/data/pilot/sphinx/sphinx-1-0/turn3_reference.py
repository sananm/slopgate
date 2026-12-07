from inspect import Parameter
import token

from sphinx.domains.python._annotations import _TypeParameterListParser
from sphinx.domains.python.type_param_outline import bound_xrefs


def spec_segments(tp_list: str) -> list[str]:
    if not tp_list.strip():
        return []
    parser = _TypeParameterListParser(tp_list)
    segments: list[str] = []
    while True:
        tokens = parser.fetch_type_param_spec()
        text = parser._build_identifier(tokens) if tokens else ''
        if text:
            segments.append(text)
        if parser.current is None:
            break
    return segments


def subscript_arguments(expr: str) -> list[str]:
    if not expr.strip():
        return []
    parser = _TypeParameterListParser(expr)
    tok = parser.fetch_token()
    while tok is not None and tok != [token.OP, '[']:
        tok = parser.fetch_token()
    if tok is None:
        return []
    inner = parser.fetch_until([token.OP, ']'])
    if inner and inner[-1] == [token.OP, ']']:
        inner = inner[:-1]
    groups: list[list] = [[]]
    depth = 0
    for t in inner:
        if t.match([token.OP, '('], [token.OP, '['], [token.OP, '{']):
            depth += 1
        elif t.match([token.OP, ')'], [token.OP, ']'], [token.OP, '}']):
            depth -= 1
        elif depth == 0 and t == [token.OP, ',']:
            groups.append([])
            continue
        groups[-1].append(t)
    return [parser._build_identifier(g) for g in groups if g]


def constraint_breakdown(tp_list: str) -> list[tuple[str, tuple[str, ...], tuple[str, ...]]]:
    if not tp_list.strip():
        return []
    parser = _TypeParameterListParser(tp_list)
    parser.parse()
    xrefs = bound_xrefs(tp_list)
    out: list[tuple[str, tuple[str, ...], tuple[str, ...]]] = []
    # parser stores (name, kind, default, bound)
    for name, _kind, _default, bound in parser.type_params:
        if bound is Parameter.empty:
            continue
        members: tuple[str, ...] = (bound,)
        sub = _TypeParameterListParser(bound)
        first = sub.fetch_token()
        if first is not None and first == [token.OP, '(']:
            inner = sub.fetch_until([token.OP, ')'])
            rest = []
            while (t := sub.fetch_token()) is not None:
                if not t.match(token.NEWLINE, token.ENDMARKER):
                    rest.append(t)
            if not rest and inner and inner[-1] == [token.OP, ')']:
                inner = inner[:-1]
                groups: list[list] = [[]]
                depth = 0
                for t in inner:
                    if t.match([token.OP, '('], [token.OP, '['], [token.OP, '{']):
                        depth += 1
                    elif t.match([token.OP, ')'], [token.OP, ']'], [token.OP, '}']):
                        depth -= 1
                    elif depth == 0 and t == [token.OP, ',']:
                        groups.append([])
                        continue
                    groups[-1].append(t)
                members = tuple(sub._build_identifier(g) for g in groups if g)
        targets = tuple(target for n, _r, target, _x in xrefs if n == name)
        out.append((name, members, targets))
    return out
