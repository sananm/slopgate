import textwrap

from seaborn.external.docscrape import NumpyDocString, Reader
from seaborn.external.docsections import docstring_outline


def docstring_summary(doc):
    parser = NumpyDocString("")
    parser._doc = Reader(textwrap.dedent(doc).split("\n"))
    parser._parse_summary()
    signature = parser["Signature"]
    summary = " ".join(line.strip() for line in parser["Summary"]).strip()
    extended = "\n".join(parser["Extended Summary"])
    return (signature, summary, extended)


def raw_sections(doc):
    parser = NumpyDocString("")
    parser._doc = Reader(textwrap.dedent(doc).split("\n"))
    parser._parse_summary()
    sections = []
    for name, content in parser._read_sections():
        if not name.startswith(".."):
            name = " ".join(s.capitalize() for s in name.split(" "))
        sections.append((name, "\n".join(content)))
    return sections


def section_spans(doc):
    lines = textwrap.dedent(doc).split("\n")
    parser = NumpyDocString("")
    reader = Reader(lines)
    parser._doc = reader
    parser._parse_summary()
    names = [name for name, _ in docstring_outline(doc)]
    spans = []
    for name in names:
        reader.seek_next_non_empty_line()
        start = reader._l
        parser._read_to_next_section()
        stop = reader._l
        while stop > start and not lines[stop - 1].strip():
            stop -= 1
        spans.append((name, start, stop))
    return spans
