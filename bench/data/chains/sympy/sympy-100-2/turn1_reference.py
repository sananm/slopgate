from xml.dom import minidom

import sympy
from sympy.printing.mathml import mathml
from sympy.matrices.expressions.transpose import Transpose


def content_matrix_cells(matrix):
    root = minidom.parseString(mathml(matrix)).documentElement
    if root.tagName != 'matrix':
        raise ValueError('content markup is not a matrix: %s' % root.tagName)
    grid = []
    for row in root.childNodes:
        if row.nodeType != row.ELEMENT_NODE or row.tagName != 'matrixrow':
            continue
        cells = []
        for cell in row.childNodes:
            if cell.nodeType != cell.ELEMENT_NODE:
                continue
            kids = cell.childNodes
            if len(kids) == 1 and kids[0].nodeType == kids[0].TEXT_NODE:
                cells.append('%s:%s' % (cell.tagName, kids[0].data))
            else:
                cells.append(cell.tagName)
        grid.append(cells)
    return grid


def transpose_rows_agree(matrix):
    grids = []
    for m in (matrix, matrix.T):
        root = minidom.parseString(mathml(m, printer='content')).documentElement
        grid = []
        for row in root.getElementsByTagName('matrixrow'):
            labels = []
            for cell in row.childNodes:
                if cell.nodeType != cell.ELEMENT_NODE:
                    continue
                kids = cell.childNodes
                if len(kids) == 1 and kids[0].nodeType == kids[0].TEXT_NODE:
                    labels.append('%s:%s' % (cell.tagName, kids[0].data))
                else:
                    labels.append(cell.tagName)
            grid.append(labels)
        grids.append(grid)
    original, transposed = grids
    columns = [[original[i][j] for i in range(len(original))] for j in range(matrix.cols)]
    return (len(original), len(transposed), columns == transposed)


def transpose_markup_shape(arg):
    expr = Transpose(arg)
    root = minidom.parseString(mathml(expr, printer='presentation')).documentElement
    if root.tagName != 'msup':
        raise ValueError('unexpected transpose markup: %s' % root.tagName)
    parts = [n for n in root.childNodes if n.nodeType == n.ELEMENT_NODE]
    if len(parts) != 2:
        raise ValueError('msup must have base and superscript')
    base, marker = parts
    marker_text = ''.join(n.data for n in marker.childNodes if n.nodeType == n.TEXT_NODE)
    return (base.tagName, marker_text, len(base.childNodes))
