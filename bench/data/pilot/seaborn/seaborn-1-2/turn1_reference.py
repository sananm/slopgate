from seaborn.external.docscrape import NumpyDocString, Reader


def param_types(text):
    parser = NumpyDocString("")
    pairs = []
    for param in parser._parse_param_list(text.split("\n")):
        if not param.name:
            continue
        for name in param.name.split(","):
            name = name.strip()
            if name:
                pairs.append((name, param.type))
    return pairs


def param_descriptions(text):
    parser = NumpyDocString("")
    descriptions = {}
    for param in parser._parse_param_list(text.split("\n")):
        body = "\n".join(param.desc)
        for name in param.name.split(","):
            name = name.strip()
            if name and name not in descriptions:
                descriptions[name] = body
    return descriptions


def docstring_paragraphs(text):
    reader = Reader(text)
    paragraphs = []
    while not reader.eof():
        reader.seek_next_non_empty_line()
        start = reader._l
        block = reader.read_to_next_empty_line()
        joined = " ".join(line.strip() for line in block).strip()
        if joined:
            paragraphs.append((start, joined))
    return paragraphs
