from sympy.physics.control import (TransferFunction, Series, Feedback,
                                   MIMOSeries, MIMOFeedback, TransferFunctionMatrix)
from sympy.printing.pretty.pretty import PrettyPrinter
from sympy.printing.pretty.stringpict import stringPict
from sympy.abc import s


def loop_gain_factors(feedback):
    if not isinstance(feedback, Feedback):
        raise TypeError("expected a SISO Feedback interconnection")
    unity = TransferFunction(1, 1, feedback.var)
    forward, backward = feedback.sys1, feedback.sys2
    fwd = list(forward.args) if isinstance(forward, Series) else [forward]
    bwd = list(backward.args) if isinstance(backward, Series) else [backward]
    if isinstance(forward, Series) and isinstance(backward, Series):
        factors = fwd + bwd
    elif isinstance(forward, Series):
        factors = fwd if backward == unity else fwd + [backward]
    elif isinstance(backward, Series):
        factors = bwd if forward == unity else [forward] + bwd
    elif forward == unity:
        factors = bwd
    elif backward == unity:
        factors = fwd
    else:
        factors = fwd + bwd
    printer = PrettyPrinter({'use_unicode': False})
    rendered = printer.doprint(feedback)
    loop_pic = printer._print(Series(*factors))
    pic, _ = stringPict.next(loop_pic)
    for line in pic.split('\n'):
        if line.strip() and line.rstrip() not in rendered:
            raise AssertionError("loop term not found in rendering")
    return [str(f) for f in factors]


def denominator_operator(feedback):
    if isinstance(feedback, MIMOFeedback):
        op = 'I + ' if feedback.sign == -1 else 'I - '
    elif isinstance(feedback, Feedback):
        op = ' + ' if feedback.sign == -1 else ' - '
    else:
        raise TypeError("expected Feedback or MIMOFeedback")
    rendered = PrettyPrinter({'use_unicode': False}).doprint(feedback)
    if op not in rendered:
        raise AssertionError("operator %r not drawn" % op)
    return op


def mimo_drawing_order(feedback):
    if not isinstance(feedback, MIMOFeedback):
        raise TypeError("expected a MIMOFeedback interconnection")

    def drawn(block):
        if isinstance(block, MIMOSeries):
            out = []
            for arg in reversed(block.args):
                out.extend(drawn(arg))
            return out
        return [block]

    blocks = drawn(MIMOSeries(feedback.sys2, feedback.sys1)) + drawn(feedback.sys1)
    rendered = PrettyPrinter({'use_unicode': False}).doprint(feedback)
    if '-1' not in rendered:
        raise AssertionError("inverse marker missing")
    labels = []
    for b in blocks:
        if isinstance(b, TransferFunctionMatrix):
            labels.append(str(b.args[0][0][0]))
        else:
            labels.append(str(b))
    return labels
