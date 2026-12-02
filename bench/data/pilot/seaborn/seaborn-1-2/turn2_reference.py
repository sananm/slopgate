from seaborn.external.docscrape import NumpyDocString, Reader
from seaborn.external.docparams import param_descriptions


def locate_params(text):
    reader = Reader(text)
    spans = []
    while not reader.eof():
        start = reader._l
        header = reader.read().strip()
        reader.read_to_next_unindented_line()
        stop = reader._l
        names = header.split(" : ")[0] if " : " in header else header
        for name in names.split(","):
            name = name.strip()
            if name:
                spans.append((name, start, stop))
    return spans


def summarize_params(text):
    parser = NumpyDocString("")
    summaries = {}
    for param in parser._parse_param_list(text.split("\n")):
        reader = Reader("\n".join(param.desc))
        reader.seek_next_non_empty_line()
        block = reader.read_to_next_empty_line()
        summary = " ".join(line.strip() for line in block).strip()
        for name in param.name.split(","):
            name = name.strip()
            if name and name not in summaries:
                summaries[name] = summary
    return summaries


def check_params(text, expected):
    parser = NumpyDocString("")
    seen = []
    duplicated = []
    for param in parser._parse_param_list(text.split("\n")):
        for name in param.name.split(","):
            name = name.strip()
            if not name:
                continue
            if name in seen:
                if name not in duplicated:
                    duplicated.append(name)
            else:
                seen.append(name)
    descriptions = param_descriptions(text)
    missing = [name for name in expected if not descriptions.get(name)]
    extra = [name for name in seen if name not in expected]
    return {"missing": missing, "extra": extra, "duplicated": duplicated}
