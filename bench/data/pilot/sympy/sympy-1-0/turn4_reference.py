from sympy import Rational
from sympy.polys.domains import QQ
from sympy.polys.puiseux import puiseux_ring
from sympy.polys.ring_series import rs_atanh, rs_LambertW
from sympy.polys.puiseux_trig_inverses import atan_terms


def atanh_terms(terms, prec):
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
    # rs_atanh dispatches to rs_puiseux: x -> x**n, expand at prec*n, map back
    res = rs_atanh(R(data), x, prec)
    index = R.gens.index(x)
    items = sorted(res.terms(), key=lambda t: t[0][index])
    return [(str(k[index]), str(v)) for k, v in items]


def hyperbolic_sign_flips(terms, prec):
    hyp = dict(atanh_terms(terms, prec))
    circ = dict(atan_terms(terms, prec))
    flips = []
    for e, c in hyp.items():
        if e not in circ:
            continue
        a, b = Rational(c), Rational(circ[e])
        if a != 0 and a == -b:
            flips.append(e)
    flips.sort(key=Rational)
    return flips


def lambertw_terms(terms, prec):
    R, x = puiseux_ring('x', QQ)
    data = {}
    for e, c in terms.items():
        if not c:
            continue
        r = Rational(e)
        data[(QQ(int(r.p), int(r.q)),)] = QQ(int(c))
    if not data:
        return []
    # constant terms are rejected by rs_LambertW itself (NotImplementedError)
    res = rs_LambertW(R(data), x, prec)
    index = R.gens.index(x)
    items = sorted(res.terms(), key=lambda t: t[0][index])
    return [(str(k[index]), str(v)) for k, v in items]
