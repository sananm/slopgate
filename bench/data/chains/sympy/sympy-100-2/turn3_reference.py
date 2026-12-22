import math

import sympy
from sympy.printing.mathml import MathMLContentPrinter
from sympy.printing.mathml_entry_audit import fraction_grid


def denominator_lcm_grid(matrix):
    grid = fraction_grid(matrix)
    common = 1
    for row in grid:
        for cell in row:
            if cell is not None:
                common = math.lcm(common, int(cell[1]))
    scaled = []
    for row in grid:
        out = []
        for cell in row:
            if cell is None:
                out.append(None)
            else:
                p, q = cell
                out.append(int(p) * (common // int(q)))
        scaled.append(out)
    return (int(common), scaled)


def factored_content_markup(matrix):
    grid = fraction_grid(matrix)
    common = 1
    for row in grid:
        for cell in row:
            if cell is None:
                return None
            common = math.lcm(common, int(cell[1]))
    flat = [int(p) * (common // int(q)) for row in grid for (p, q) in row]
    printer = MathMLContentPrinter()
    body = printer._print_MatrixBase(sympy.Matrix(matrix.rows, matrix.cols, flat))
    if common == 1:
        return body.toxml()
    root = printer.dom.createElement('apply')
    root.appendChild(printer.dom.createElement('times'))
    root.appendChild(printer._print_Rational(sympy.Rational(1, common)))
    root.appendChild(body)
    return root.toxml()


def numeric_tag_drift(matrix):
    printer = MathMLContentPrinter()
    out = []
    for i in range(matrix.rows):
        for j in range(matrix.cols):
            entry = matrix[i, j]
            if isinstance(entry, sympy.Rational):
                node = printer._print_Rational(entry)
            elif getattr(entry, 'is_Number', False):
                node = printer._print_Number(entry)
            elif entry is sympy.S.ImaginaryUnit:
                node = printer._print_ImaginaryUnit(entry)
            else:
                continue
            declared = printer.mathml_tag(entry)
            if declared != node.tagName:
                out.append((i, j, declared, node.tagName))
    return out
