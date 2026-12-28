from xml.dom import minidom

import sympy
from sympy.printing.mathml import MathMLContentPrinter
from sympy.printing.mathml_matrix_audit import content_matrix_cells


def fraction_grid(matrix):
    printer = MathMLContentPrinter()
    root = printer._print_MatrixBase(matrix)
    grid = []
    for row in root.childNodes:
        if row.nodeType != row.ELEMENT_NODE or row.tagName != 'matrixrow':
            continue
        decoded = []
        for cell in row.childNodes:
            if cell.nodeType != cell.ELEMENT_NODE:
                continue
            value = None
            if cell.tagName == 'cn' and len(cell.childNodes) == 1 and cell.firstChild.nodeType == cell.TEXT_NODE:
                try:
                    value = (int(cell.firstChild.data), 1)
                except ValueError:
                    value = None
            elif cell.tagName == 'apply':
                kids = [k for k in cell.childNodes if k.nodeType == k.ELEMENT_NODE]
                if len(kids) == 3 and kids[0].tagName == 'divide' and all(k.tagName == 'cn' for k in kids[1:]):
                    try:
                        value = (int(kids[1].firstChild.data), int(kids[2].firstChild.data))
                    except (ValueError, AttributeError):
                        value = None
            decoded.append(value)
        grid.append(decoded)
    return grid


def tag_mismatches(matrix):
    printer = MathMLContentPrinter()
    root = printer._print_MatrixBase(matrix)
    rows = [r for r in root.childNodes if r.nodeType == r.ELEMENT_NODE and r.tagName == 'matrixrow']
    out = []
    for i, row in enumerate(rows):
        cells = [c for c in row.childNodes if c.nodeType == c.ELEMENT_NODE]
        for j, cell in enumerate(cells):
            declared = printer.mathml_tag(matrix[i, j])
            emitted = cell.tagName
            if emitted == 'apply':
                ops = [k for k in cell.childNodes if k.nodeType == k.ELEMENT_NODE]
                if ops:
                    emitted = ops[0].tagName
            if declared != emitted:
                out.append((i, j, declared, emitted))
    return out


def operator_census(matrix):
    printer = MathMLContentPrinter()
    labels = content_matrix_cells(matrix)
    counts = {}
    order = []
    for i, row in enumerate(labels):
        for j, label in enumerate(row):
            if label == 'apply':
                node = printer._print(matrix[i, j])
                ops = [k for k in node.childNodes if k.nodeType == k.ELEMENT_NODE]
                if ops:
                    label = 'apply:' + ops[0].tagName
            if label not in counts:
                counts[label] = 0
                order.append(label)
            counts[label] += 1
    return [(label, counts[label]) for label in order]
