from sympy import Rational
from sympy.polys.domains import QQ
from sympy.polys.puiseux import puiseux_ring
from sympy.polys.ring_series import rs_atan, rs_cot
from sympy.polys.puiseux_reciprocals import reciprocal_terms


def atan_terms(terms, prec):
    R, x = puiseux_ring('x', QQ)
    data = {}
    for e, c in terms.items():
        if not c:
            continue
        r = Rational(e)
        if r == 0:
            raise ValueError('constant term not supported')
        data[(QQ(int(r.p), int(r.q)),)] = QQ(int(c))
    if not data:
        return []
    # rs_atan dispatches to rs_puiseux: x -> x**n, expand at prec*n, map back
    res = rs_atan(R(data), x, prec)
    index = R.gens.index(x)
    items = sorted(res.terms(), key=lambda t: t[0][index])
    return [(str(k[index]), str(v)) for k, v in items]


def cot_terms(terms, prec):
    R, x = puiseux_ring('x', QQ)
    data = {}
    for e, c in terms.items():
        if not c:
            continue
        r = Rational(e)
        if r == 0:
            raise ValueError('constant term not supported')
        data[(QQ(int(r.p), int(r.q)),)] = QQ(int(c))
    if not data:
        raise ZeroDivisionError('cot of the zero series')
    # rs_cot shifts by the leading exponent m, inverts sin/x**m, then rs_trunc at prec
    res = rs_cot(R(data), x, prec)
    index = R.gens.index(x)
    items = sorted(res.terms(), key=lambda t: t[0][index])
    return [(str(k[index]), str(v)) for k, v in items]


def cot_regular_part(terms, prec):
    cot_list = cot_terms(terms, prec)
    rec_list = reciprocal_terms(terms, prec)
    R, x = puiseux_ring('x', QQ)
    index = R.gens.index(x)
    polys = []
    for pairs in (cot_list, rec_list):
        data = {}
        for e, c in pairs:
            r, q = Rational(e), Rational(c)
            data[(QQ(int(r.p), int(r.q)),)] = QQ(int(q.p), int(q.q))
        polys.append(R(data))
    diff = polys[0] - polys[1]
    items = sorted(diff.terms(), key=lambda t: t[0][index])
    return [(str(k[index]), str(v)) for k, v in items]
