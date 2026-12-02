import re
import textwrap

from seaborn.external.docscrape import NumpyDocString, Reader
from seaborn.external.docsplit import docstring_summary


def section_title_lines(doc):
    lines = textwrap.dedent(doc).split("\n")
    parser = NumpyDocString("")
    reader = Reader(lines)
    parser._doc = reader
    parser._parse_summary()
    titles = []
    while not reader.eof():
        reader.seek_next_non_empty_line()
        if reader.eof():
            break
        start = reader._l
        parser._read_to_next_section()
        titles.append((start, lines[start].strip()))
    return titles


def short_underlines(doc):
    lines = textwrap.dedent(doc).split("\n")
    parser = NumpyDocString("")
    reader = Reader(lines)
    parser._doc = reader
    found = []
    for i in range(len(lines) - 1):
        title = lines[i].strip()
        under = lines[i + 1].strip()
        if not title or not under:
            continue
        if set(title) <= set("-=") and len(set(title)) == 1:
            continue
        if len(set(under)) != 1 or under[0] not in "-=":
            continue
        reader.reset()
        reader._l = i
        if parser._is_at_section():
            continue
        found.append((i, title, len(title), len(under)))
    return found


def summary_bounds(doc):
    lines = textwrap.dedent(doc).split("\n")
    bounds = {"signature": None, "summary": None, "extended": None}
    signature, summary, _ = docstring_summary(doc)
    if not signature and not summary:
        return bounds
    parser = NumpyDocString("")
    reader = Reader(lines)
    parser._doc = reader
    pattern = re.compile(r'^([\w., ]+=)?\s*[\w\.]+\(.*\)$')
    while True:
        reader.seek_next_non_empty_line()
        start = reader._l
        block = reader.read_to_next_empty_line()
        text = " ".join(s.strip() for s in block).strip()
        if pattern.match(text):
            bounds["signature"] = (start, reader._l)
            if not parser._is_at_section():
                continue
        break
    if block:
        bounds["summary"] = (start, reader._l)
    if not parser._is_at_section():
        reader.seek_next_non_empty_line()
        start = reader._l
        parser._read_to_next_section()
        stop = reader._l
        while stop > start and not lines[stop - 1].strip():
            stop -= 1
        if stop > start:
            bounds["extended"] = (start, stop)
    return bounds
