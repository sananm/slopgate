from unittest import mock

from sympy.core.function import Function
from sympy.core.symbol import Symbol
from sympy.core.sympify import sympify
from sympy.matrices.expressions.matexpr import MatrixSymbol
from sympy.printing import aesaracode
from sympy.printing.aesaracode import AesaraPrinter
from sympy.printing.pretty.feedback_leaf_cache import shared_leaf_growth


def signal_cache_entries(signals, dtypes=None, broadcastables=None):
    class _Recorder:
        def dot(self, left, right):
            return ('dot', left, right)

        def tensor(self, *args, **kwargs):
            return kwargs.get('name', args[0] if args else None)

        def __getattr__(self, attr):
            return lambda *args, **kwargs: (attr,) + args

    dtypes = dtypes or {}
    broadcastables = broadcastables or {}
    printer = AesaraPrinter(cache={})
    with mock.patch.object(aesaracode, 'aet', _Recorder(), create=True):
        for func_name, arg_texts in signals:
            if not arg_texts:
                raise ValueError("signal %s needs at least one argument" % func_name)
            applied = Function(func_name)(*[sympify(a) for a in arg_texts])
            by_dtype = {applied: dtypes[func_name]} if func_name in dtypes else {}
            by_bc = ({applied: tuple(broadcastables[func_name])}
                     if func_name in broadcastables else {})
            printer._print_AppliedUndef(applied, dtypes=by_dtype,
                                        broadcastables=by_bc)
    entries = []
    for key in printer.cache:
        name, _cls, args, dtype, bc = key
        entries.append((name, tuple(str(a) for a in args), dtype, bc))
    return entries


def predicted_leaf_growth(products):
    printer = AesaraPrinter(cache={})
    seen = set()
    predicted = []
    for labels, size in products:
        if not labels:
            raise ValueError("need at least one matrix label")
        new = 0
        for label in labels:
            key = printer._get_key(MatrixSymbol(label, size, size),
                                   dtype='floatX', broadcastable=(None, None))
            if key not in seen:
                seen.add(key)
                new += 1
        predicted.append(new)
    observed = shared_leaf_growth(products)
    if observed != predicted:
        raise AssertionError("prediction %r disagrees with printer %r"
                             % (predicted, observed))
    return predicted


def shared_variable_names(matrices, signals, scalars):
    class _Recorder:
        def dot(self, left, right):
            return ('dot', left, right)

        def tensor(self, *args, **kwargs):
            return kwargs.get('name', args[0] if args else None)

        def __getattr__(self, attr):
            return lambda *args, **kwargs: (attr,) + args

    printer = AesaraPrinter(cache={})
    with mock.patch.object(aesaracode, 'aet', _Recorder(), create=True):
        for label, size in matrices:
            printer._print_MatrixSymbol(MatrixSymbol(label, size, size))
        for func_name, arg_texts in signals:
            if not arg_texts:
                raise ValueError("signal %s needs at least one argument" % func_name)
            applied = Function(func_name)(*[sympify(a) for a in arg_texts])
            printer._print_AppliedUndef(applied)
        for name in scalars:
            printer._get_or_create(Symbol(name))
    counts = {}
    for key in printer.cache:
        counts[key[0]] = counts.get(key[0], 0) + 1
    return sorted((name, n) for name, n in counts.items() if n > 1)
