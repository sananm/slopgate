from unittest import mock

from sympy.core.numbers import Rational
from sympy.matrices.expressions.matexpr import MatrixSymbol
from sympy.matrices.expressions.matpow import MatPow
from sympy.physics.control import (TransferFunction, TransferFunctionMatrix,
                                   Feedback, MIMOFeedback)
from sympy.printing import aesaracode
from sympy.printing.aesaracode import AesaraPrinter
from sympy.printing.pretty.feedback_layout import (denominator_operator,
                                                   mimo_drawing_order)
from sympy.abc import s


def matpow_dot_chain(label, exponent, size=2):
    class _Recorder:
        def dot(self, left, right):
            return ('dot', left, right)

        def tensor(self, *args, **kwargs):
            if 'name' in kwargs:
                return kwargs['name']
            for arg in args:
                if isinstance(arg, str) and arg != 'floatX':
                    return arg
            return ('tensor',) + args

        def __getattr__(self, attr):
            return lambda *args, **kwargs: (attr,) + args

    power = MatPow(MatrixSymbol(label, size, size), exponent)
    printer = AesaraPrinter(cache={})
    with mock.patch.object(aesaracode, 'aet', _Recorder(), create=True):
        try:
            return printer._print_MatPow(power)
        except NotImplementedError:
            return None


def neumann_lowering(feedback, order):
    op = denominator_operator(feedback)
    if order < 0:
        raise ValueError("order must be non-negative")
    alternating = op.rstrip().endswith('+')
    size = feedback.sys1.num_outputs if isinstance(feedback, MIMOFeedback) else 1
    terms = []
    for k in range(order + 1):
        sign = '-' if (alternating and k % 2) else '+'
        chain = matpow_dot_chain('L', k, size)
        if chain is None:
            dots = None
        else:
            dots = 0
            while isinstance(chain, tuple) and chain and chain[0] == 'dot':
                dots += 1
                chain = chain[1]
        terms.append((sign, k, dots))
    return terms


def loop_power_blocks(feedback, exponent):
    drawn = mimo_drawing_order(feedback)
    inner = drawn[:-1]
    chain = matpow_dot_chain('L', exponent, feedback.sys1.num_outputs)
    if chain is None:
        return []

    def flatten(node):
        if isinstance(node, tuple) and node and node[0] == 'dot':
            return flatten(node[1]) + flatten(node[2])
        return [node]

    out = []
    for leaf in flatten(chain):
        if leaf == 'L':
            out.extend(inner)
        else:
            out.append(str(leaf))
    return out
