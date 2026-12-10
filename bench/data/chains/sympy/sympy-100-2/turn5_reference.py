import sympy
from sympy.printing.mathml import MathMLContentPrinter
from sympy.printing.mathml_float_audit import float_literal_grid


def row_sum_markup(matrix):
    printer = MathMLContentPrinter()
    grid = float_literal_grid(matrix)
    out = []
    for i, row in enumerate(grid):
        floats = [matrix[i, j] for j, text in enumerate(row) if text is not None]
        if not floats:
            out.append(None)
        elif len(floats) == 1:
            out.append(printer._print_Float(floats[0]).toxml())
        else:
            node = printer._print_AssocOp(sympy.Add(*floats, evaluate=False))
            out.append(node.toxml())
    return out


def row_operand_labels(matrix):
    printer = MathMLContentPrinter()
    grid = float_literal_grid(matrix)
    out = []
    for i, row in enumerate(grid):
        entries = [matrix[i, j] for j in range(matrix.cols)]
        if len(entries) >= 2:
            node = printer._print_AssocOp(sympy.Add(*entries, evaluate=False))
            kids = [k for k in node.childNodes if k.nodeType == k.ELEMENT_NODE][1:]
        else:
            kids = [printer._print(e) for e in entries]
        labels = []
        for j, kid in enumerate(kids):
            if row[j] is not None:
                labels.append('float:' + row[j])
            elif kid.tagName == 'apply':
                ops = [k for k in kid.childNodes if k.nodeType == k.ELEMENT_NODE]
                labels.append('apply:' + ops[0].tagName if ops else 'apply')
            else:
                labels.append(kid.tagName)
        out.append(labels)
    return out


def column_float_products(matrix):
    printer = MathMLContentPrinter()
    grid = float_literal_grid(matrix)
    out = []
    for j in range(matrix.cols):
        rows = [i for i in range(matrix.rows) if grid[i][j] is not None]
        if len(rows) < 2:
            continue
        product = sympy.Mul(*[matrix[i, j] for i in rows], evaluate=False)
        node = printer._print_AssocOp(product)
        kids = [k for k in node.childNodes if k.nodeType == k.ELEMENT_NODE]
        texts = tuple(''.join(t.data for t in k.childNodes if t.nodeType == t.TEXT_NODE) for k in kids[1:])
        out.append((j, kids[0].tagName, texts))
    return out
