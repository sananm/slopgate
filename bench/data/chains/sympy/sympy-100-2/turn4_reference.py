import sympy
from sympy.printing.mathml import MathMLContentPrinter
from sympy.printing.mathml_rational_audit import numeric_tag_drift


def float_literal_grid(matrix):
    printer = MathMLContentPrinter()
    grid = []
    for i in range(matrix.rows):
        row = []
        for j in range(matrix.cols):
            entry = matrix[i, j]
            if isinstance(entry, sympy.Float):
                node = printer._print_Float(entry)
                text = ''.join(k.data for k in node.childNodes if k.nodeType == k.TEXT_NODE)
                row.append(text)
            else:
                row.append(None)
        grid.append(row)
    return grid


def piecewise_branch_tags(expr):
    printer = MathMLContentPrinter()
    try:
        root = printer._print_Piecewise(expr)
    except ValueError:
        return None
    out = []
    for piece in root.childNodes:
        if piece.nodeType != piece.ELEMENT_NODE:
            continue
        tags = []
        for part in piece.childNodes:
            if part.nodeType != part.ELEMENT_NODE:
                continue
            tag = part.tagName
            if tag == 'apply':
                ops = [k for k in part.childNodes if k.nodeType == k.ELEMENT_NODE]
                if ops:
                    tag = ops[0].tagName
            tags.append(tag)
        cond = tags[1] if len(tags) > 1 else None
        out.append((piece.tagName, tags[0], cond))
    return out


def numeric_drift_summary(matrix):
    printer = MathMLContentPrinter()
    flagged = {}
    for (i, j, _declared, _emitted) in numeric_tag_drift(matrix):
        flagged[(i, j)] = 'tag'
    for i in range(matrix.rows):
        for j in range(matrix.cols):
            entry = matrix[i, j]
            if (i, j) in flagged or not isinstance(entry, sympy.Float):
                continue
            generic = printer._print_Number(entry).firstChild.data
            dedicated = printer._print_Float(entry).firstChild.data
            if generic != dedicated:
                flagged[(i, j)] = 'text'
    return [(i, j, flagged[(i, j)]) for (i, j) in sorted(flagged)]
