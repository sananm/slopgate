from unittest import mock

from sympy.core.sympify import sympify
from sympy.matrices.expressions.matexpr import MatrixSymbol
from sympy.matrices.expressions.matmul import MatMul
from sympy.printing import aesaracode
from sympy.printing.aesaracode import AesaraPrinter
from sympy.printing.pretty.feedback_product_lowering import matmul_dot_chain


def gain_cache_entries(labels, coefficient=1, size=2):
    class _Recorder:
        def dot(self, left, right):
            return ('dot', left, right)

        def tensor(self, *args, **kwargs):
            return kwargs.get('name', args[0] if args else None)

        def __getattr__(self, attr):
            return lambda *args, **kwargs: (attr,) + args

    if not labels:
        raise ValueError("need at least one matrix label")
    coeff = sympify(coefficient)
    symbols = [MatrixSymbol(label, size, size) for label in labels]
    args = symbols if coeff == 1 else [coeff] + symbols
    printer = AesaraPrinter(cache={})
    with mock.patch.object(aesaracode, 'aet', _Recorder(), create=True):
        chain = printer._print_MatMul(MatMul(*args))
    if chain != matmul_dot_chain(labels, coefficient, size):
        raise AssertionError("dot chain disagrees with matmul_dot_chain")
    entries = []
    for key in printer.cache:
        name, cls, _args, dtype, broadcastable = key
        entries.append((name, cls.__name__, dtype, broadcastable))
    return entries


def shared_leaf_growth(products):
    class _Recorder:
        def dot(self, left, right):
            return ('dot', left, right)

        def tensor(self, *args, **kwargs):
            return kwargs.get('name', args[0] if args else None)

        def __getattr__(self, attr):
            return lambda *args, **kwargs: (attr,) + args

    printer = AesaraPrinter(cache={})
    growth = []
    for labels, size in products:
        if not labels:
            raise ValueError("need at least one matrix label")
        expected = matmul_dot_chain(labels, 1, size)
        expected_leaves = []
        stack = [expected]
        while stack:
            node = stack.pop()
            if isinstance(node, tuple) and node and node[0] == 'dot':
                stack.append(node[2])
                stack.append(node[1])
            else:
                expected_leaves.append(node)
        before = len(printer.cache)
        with mock.patch.object(aesaracode, 'aet', _Recorder(), create=True):
            leaves = [printer._print_MatrixSymbol(MatrixSymbol(label, size, size))
                      for label in labels]
        if leaves != expected_leaves:
            raise AssertionError("leaves disagree with matmul_dot_chain")
        growth.append(len(printer.cache) - before)
    return growth


def typed_dot_chain(labels, coefficient=1, dtypes=None, size=2):
    class _Recorder:
        def dot(self, left, right):
            return ('dot', left, right)

        def tensor(self, *args, **kwargs):
            if 'shape' in kwargs:
                bc = kwargs['shape']
            else:
                bc = kwargs.get('broadcastable')
            return (kwargs.get('name'), kwargs.get('dtype'), bc)

        def __getattr__(self, attr):
            return lambda *args, **kwargs: (attr,) + args

    if not labels:
        raise ValueError("need at least one matrix label")
    dtypes = dtypes or {}
    coeff = sympify(coefficient)
    symbols = [MatrixSymbol(label, size, size) for label in labels]
    args = symbols if coeff == 1 else [coeff] + symbols
    by_symbol = {}
    for arg in args:
        name = getattr(arg, 'name', None)
        if isinstance(name, str) and name in dtypes:
            by_symbol[arg] = dtypes[name]
    printer = AesaraPrinter(cache={})
    with mock.patch.object(aesaracode, 'aet', _Recorder(), create=True):
        chain = printer._print_MatMul(MatMul(*args), dtypes=by_symbol)

    def names_only(node):
        if isinstance(node, tuple) and node and node[0] == 'dot':
            return ('dot', names_only(node[1]), names_only(node[2]))
        if isinstance(node, tuple) and len(node) == 3 and isinstance(node[0], str):
            return node[0]
        return node

    if names_only(chain) != matmul_dot_chain(labels, coefficient, size):
        raise AssertionError("typed chain disagrees with matmul_dot_chain")
    return chain
