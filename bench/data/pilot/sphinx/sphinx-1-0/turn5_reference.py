import token

from sphinx.domains.python._annotations import _TypeParameterListParser
from sphinx.domains.python.signature_layout import operator_spacing
from sphinx.domains.python.type_param_segments import spec_segments
from sphinx.pycode.parser import dedent_docstring


def declaration_outline(doc: str) -> list[tuple[int, int, list[str]]]:
    text = dedent_docstring(doc)
    if not text:
        return []
    out: list[tuple[int, int, list[str]]] = []
    for lineno, line in enumerate(text.split('\n'), start=1):
        if not line.strip():
            continue
        indent = len(line) - len(line.lstrip(' '))
        out.append((lineno, indent, spec_segments(line)))
    return out


def operator_styles_by_line(doc: str) -> list[tuple[int, str, str]]:
    text = dedent_docstring(doc)
    if not text:
        return []
    out: list[tuple[int, str, str]] = []
    for lineno, line in enumerate(text.split('\n'), start=1):
        if not line.strip():
            continue
        for op, style in operator_spacing(line):
            out.append((lineno, op, style))
    return out


def normalised_declarations(doc: str) -> list[tuple[int, str, bool]]:
    text = dedent_docstring(doc)
    if not text:
        return []
    out: list[tuple[int, str, bool]] = []
    for lineno, line in enumerate(text.split('\n'), start=1):
        source = line.strip()
        if not source:
            continue
        parser = _TypeParameterListParser(source)
        tokens = []
        while (tok := parser.fetch_token()) is not None:
            tokens.append(tok)
        normalised = parser._build_identifier(tokens) if tokens else ''
        out.append((lineno, normalised, normalised != source))
    return out
