import textwrap

from seaborn.external.docscrape import NumpyDocString, Reader
from seaborn.external.docaudit import check_params


def docstring_outline(doc):
    parser = NumpyDocString("")
    parser._doc = Reader(textwrap.dedent(doc).split("\n"))
    parser._parse_summary()
    param_like = ("Parameters", "Other Parameters", "Attributes", "Methods")
    return_like = ("Returns", "Yields", "Raises", "Warns", "Receives")
    outline = []
    for name, content in parser._read_sections():
        if not name.startswith(".."):
            name = " ".join(s.capitalize() for s in name.split(" "))
        if name in param_like:
            size = len(parser._parse_param_list(content))
        elif name in return_like:
            size = len(parser._parse_param_list(content, single_element_is_type=True))
        else:
            size = len(content)
        outline.append((name, size))
    return outline


def return_entries(doc):
    parsed = NumpyDocString(doc)
    params = parsed["Returns"] or parsed["Yields"]
    entries = []
    for param in params:
        first = param.desc[0].strip() if param.desc else ""
        entries.append((param.name, param.type, first))
    return entries


def audit_docstring(doc, expected):
    parsed = NumpyDocString(doc)
    lines = []
    for param in list(parsed["Parameters"]) + list(parsed["Other Parameters"]):
        header = f"{param.name} : {param.type}" if param.type else param.name
        lines.append(header)
        for line in param.desc:
            lines.append("    " + line if line else "")
    return check_params("\n".join(lines), list(expected))
