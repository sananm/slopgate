from sympy import Rational
from sympy.polys.domains import QQ
from sympy.polys.puiseux import puiseux_ring
from sympy.polys.ring_series import rs_puiseux, rs_series_inversion
from sympy.polys.puiseux_expansions import cos_sin_terms


def reciprocal_terms(terms, prec):
    R, x = puiseux_ring('x', QQ)
    data = {}
    for e, c in terms.items():
        if not c:
            continue
        r = Rational(e)
        data[(QQ(int(r.p), int(r.q)),)] = QQ(int(c))
    p = R(data)
    # rs_puiseux ramifies x -> x**n, inverts at prec*n, then maps back
    res = rs_puiseux(rs_series_inversion, p, x, prec)
    index = R.gens.index(x)
    items = sorted(res.terms(), key=lambda t: t[0][index])
    return [(str(k[index]), str(v)) for k, v in items]


def sec_terms(terms, prec):
    cos_list, _ = cos_sin_terms(terms, prec)
    R, x = puiseux_ring('x', QQ)
    data = {}
    for e, c in cos_list:
        r, q = Rational(e), Rational(c)
        data[(QQ(int(r.p), int(r.q)),)] = QQ(int(q.p), int(q.q))
    res = rs_puiseux(rs_series_inversion, R(data), x, prec)
    index = R.gens.index(x)
    items = sorted(res.terms(), key=lambda t: t[0][index])
    return [(str(k[index]), str(v)) for k, v in items]


def tan_terms(terms, prec):
    cos_list, sin_list = cos_sin_terms(terms, prec)
    R, x = puiseux_ring('x', QQ)
    index = R.gens.index(x)
    polys = []
    for pairs in (cos_list, sin_list):
        data = {}
        for e, c in pairs:
            r, q = Rational(e), Rational(c)
            data[(QQ(int(r.p), int(r.q)),)] = QQ(int(q.p), int(q.q))
        polys.append(R(data))
    sec = rs_puiseux(rs_series_inversion, polys[0], x, prec)
    prod = polys[1] * sec
    kept = [(k, v) for k, v in prod.terms() if k[index] < prec]
    items = sorted(kept, key=lambda t: t[0][index])
    return [(str(k[index]), str(v)) for k, v in items]
