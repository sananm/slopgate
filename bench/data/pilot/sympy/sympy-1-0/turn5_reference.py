from sympy import Rational
from sympy.polys.domains import QQ
from sympy.polys.puiseux import puiseux_ring
from sympy.polys.ring_series import rs_asinh
from sympy.polys.puiseux_hyperbolic_inverses import atanh_terms


def asinh_terms(terms, prec):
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
    # rs_asinh dispatches to rs_puiseux: x -> x**n, expand at prec*n, map back
    res = rs_asinh(R(data), x, prec)
    index = R.gens.index(x)
    items = sorted(res.terms(), key=lambda t: t[0][index])
    return [(str(k[index]), str(v)) for k, v in items]


def hyperbolic_inverse_gap(terms, prec):
    hyp_t = atanh_terms(terms, prec)
    hyp_s = asinh_terms(terms, prec)
    R, x = puiseux_ring('x', QQ)
    index = R.gens.index(x)
    polys = []
    for pairs in (hyp_t, hyp_s):
        data = {}
        for e, c in pairs:
            r, q = Rational(e), Rational(c)
            data[(QQ(int(r.p), int(r.q)),)] = QQ(int(q.p), int(q.q))
        polys.append(R(data))
    diff = polys[0] - polys[1]
    items = sorted(diff.terms(), key=lambda t: t[0][index])
    return [(str(k[index]), str(v)) for k, v in items if v]


def leading_agreement(terms, prec):
    s_list = asinh_terms(terms, prec)
    gap = hyperbolic_inverse_gap(terms, prec)
    if not gap:
        return (len(s_list), None)
    first = gap[0][0]
    bound = Rational(first)
    count = 0
    for e, _ in s_list:
        if Rational(e) < bound:
            count += 1
    return (count, first)
