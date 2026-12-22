from unittest import mock

from sympy.core.sympify import sympify
from sympy.matrices.expressions.matexpr import MatrixSymbol
from sympy.matrices.expressions.matmul import MatMul
from sympy.printing import aesaracode
from sympy.printing.aesaracode import AesaraPrinter
from sympy.printing.pretty.feedback_lowering import matpow_dot_chain


def matmul_dot_chain(labels, coefficient=1, size=2):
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
    product = MatMul(*args)
    printer = AesaraPrinter(cache={})
    with mock.patch.object(aesaracode, 'aet', _Recorder(), create=True):
        return printer._print_MatMul(product)


def cached_tensor_leaves(labels, dtypes=None, size=2):
    class _Recorder:
        def dot(self, left, right):
            return ('dot', left, right)

        def tensor(self, *args, **kwargs):
            return kwargs.get('name', args[0] if args else None)

        def __getattr__(self, attr):
            return lambda *args, **kwargs: (attr,) + args

    if not labels:
        raise ValueError("need at least one matrix label")
    dtypes = dtypes or {}
    symbols = [MatrixSymbol(label, size, size) for label in labels]
    by_symbol = {sym: dtypes[sym.name] for sym in symbols if sym.name in dtypes}
    printer = AesaraPrinter(cache={})
    with mock.patch.object(aesaracode, 'aet', _Recorder(), create=True):
        printer._print_MatMul(MatMul(*symbols), dtypes=by_symbol)
    leaves = []
    for sym in symbols:
        key = printer._get_key(sym, dtype=by_symbol.get(sym, 'floatX'),
                               broadcastable=(None, None))
        if key not in printer.cache:
            raise AssertionError("leaf %s was not cached" % sym.name)
        entry = (key[0], key[3], key[4])
        if entry not in leaves:
            leaves.append(entry)
    return leaves


def lowered_dot_count(labels, exponent, size=2):
    if not labels:
        raise ValueError("need at least one matrix label")
    power = matpow_dot_chain('L', exponent, size)
    if power is None:
        return None
    count = 0
    node = power
    while isinstance(node, tuple) and node and node[0] == 'dot':
        count += 1
        node = node[1]
    node = matmul_dot_chain(labels, 1, size)
    while isinstance(node, tuple) and node and node[0] == 'dot':
        count += 1
        node = node[1]
    return count