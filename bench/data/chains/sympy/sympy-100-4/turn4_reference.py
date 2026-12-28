from fractions import Fraction

from sympy.polys.domains import QQ, QQ_I
from sympy.polys.densebasic import dmp_ground, dmp_one, dmp_strip
from sympy.polys.densearith import dmp_mul, dmp_pow, dmp_mul_ground
from sympy.polys.factortools import dmp_factor_list, dmp_factor_list_include
from sympy.polys.gaussian_rational_factor import gaussian_rational_factor_list


def dispatched_factor_list(f, u):
    def to_dom(p):
        if isinstance(p, list):
            return [to_dom(x) for x in p]
        re, im = p if isinstance(p, tuple) else (p, 0)
        re, im = Fraction(re), Fraction(im)
        return QQ_I(QQ(re.numerator, re.denominator),
                    QQ(im.numerator, im.denominator))

    def to_py(p):
        if isinstance(p, list):
            return [to_py(x) for x in p]
        return (Fraction(int(p.x.numerator), int(p.x.denominator)),
                Fraction(int(p.y.numerator), int(p.y.denominator)))

    # the generic dispatcher strips monomial content and ground content
    # itself before routing QQ_I input to the Gaussian-field factorizer
    coeff, factors = dmp_factor_list(to_dom(f), u, QQ_I)
    return to_py(coeff), [(to_py(fac), int(k)) for fac, k in factors]


def folded_factor_list(f, u):
    def to_dom(p):
        if isinstance(p, list):
            return [to_dom(x) for x in p]
        re, im = p if isinstance(p, tuple) else (p, 0)
        re, im = Fraction(re), Fraction(im)
        return QQ_I(QQ(re.numerator, re.denominator),
                    QQ(im.numerator, im.denominator))

    def to_py(p):
        if isinstance(p, list):
            return [to_py(x) for x in p]
        return (Fraction(int(p.x.numerator), int(p.x.denominator)),
                Fraction(int(p.y.numerator), int(p.y.denominator)))

    # the coefficient is multiplied into the FIRST factor only, whatever
    # its multiplicity; with no factors it becomes a ground polynomial
    included = dmp_factor_list_include(to_dom(f), u, QQ_I)
    return [(to_py(fac), int(k)) for fac, k in included]


def factorizations_agree(f, u):
    def to_dom(p):
        if isinstance(p, list):
            return [to_dom(x) for x in p]
        re, im = p if isinstance(p, tuple) else (p, 0)
        re, im = Fraction(re), Fraction(im)
        return QQ_I(QQ(re.numerator, re.denominator),
                    QQ(im.numerator, im.denominator))

    def to_py(p):
        if isinstance(p, list):
            return [to_py(x) for x in p]
        return (Fraction(int(p.x.numerator), int(p.x.denominator)),
                Fraction(int(p.y.numerator), int(p.y.denominator)))

    F = dmp_strip(to_dom(f), u)
    wrapped = gaussian_rational_factor_list(f, u)
    d_coeff, d_factors = dmp_factor_list(F, u, QQ_I)
    dispatched = (to_py(d_coeff), [(to_py(g), int(k)) for g, k in d_factors])

    included = dmp_factor_list_include(F, u, QQ_I)
    coeff = to_dom(wrapped[0])
    w_factors = [(to_dom(g), int(k)) for g, k in wrapped[1]]
    if w_factors:
        first, k0 = w_factors[0]
        expected = [(dmp_mul_ground(first, coeff, u, QQ_I), k0)] + w_factors[1:]
    else:
        expected = [(dmp_ground(coeff, u), 1)]
    consistent = (wrapped == dispatched and
                  [(g, int(k)) for g, k in included] == expected)

    h = dmp_one(u, QQ_I)
    for g, k in included:
        h = dmp_mul(h, dmp_pow(g, int(k), u, QQ_I), u, QQ_I)
    faithful = h == F
    return bool(consistent), bool(faithful)
