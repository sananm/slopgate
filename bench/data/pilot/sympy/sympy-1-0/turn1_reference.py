from math import gcd

from sympy import Rational
from sympy.polys.domains import QQ
from sympy.polys.puiseux import puiseux_ring
from sympy.polys.ring_series import rs_is_puiseux, rs_exp, rs_cos_sin, pow_xin


def ramification_index(exponents):
    R, x = puiseux_ring('x', QQ)
    data = {}
    for e in exponents:
        r = Rational(e)
        data[(QQ(int(r.p), int(r.q)),)] = QQ(1)
    p = R(data)
    if not rs_is_puiseux(p, x):
        return 1
    index = R.gens.index(x)
    n = 1
    for k in p.itermonoms():
        den = int(k[index].denominator)
        n = n * den // gcd(n, den)
    # sanity: substituting x -> x**n must give a regular series
    if rs_is_puiseux(pow_xin(p, index, n), x):
        raise RuntimeError('ramification index computation failed')
    return n


def exp_terms(terms, prec):
    R, x = puiseux_ring('x', QQ)
    data = {}
    for e, c in terms.items():
        if not c:
            continue
        r = Rational(e)
        if r == 0:
            raise ValueError('constant term not supported')
        data[(QQ(int(r.p), int(r.q)),)] = QQ(int(c))
    p = R(data)
    if not p:
        return [('0', '1')]
    res = rs_exp(p, x, prec)
    index = R.gens.index(x)
    items = sorted(res.terms(), key=lambda t: t[0][index])
    return [(str(k[index]), str(v)) for k, v in items]


def cos_sin_terms(terms, prec):
    R, x = puiseux_ring('x', QQ)
    data = {}
    for e, c in terms.items():
        if not c:
            continue
        r = Rational(e)
        if r == 0:
            raise ValueError('constant term not supported')
        data[(QQ(int(r.p), int(r.q)),)] = QQ(int(c))
    p = R(data)
    if not p:
        # rs_cos_sin returns (0, 0) for the zero series; cos(0) is 1
        return ([('0', '1')], [])
    c, s = rs_cos_sin(p, x, prec)
    index = R.gens.index(x)
    out = []
    for part in (c, s):
        items = sorted(part.terms(), key=lambda t: t[0][index])
        out.append([(str(k[index]), str(v)) for k, v in items])
    return (out[0], out[1])
