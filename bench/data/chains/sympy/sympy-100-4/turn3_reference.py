from fractions import Fraction

from sympy.polys.domains import QQ, ZZ_I, QQ_I
from sympy.polys.densebasic import dmp_convert, dmp_ground_LC
from sympy.polys.densearith import dmp_mul_ground
from sympy.polys.densetools import dmp_clear_denoms
from sympy.polys.factortools import dmp_qq_i_factor
from sympy.polys.gaussian_ground_content import gaussian_factor_list


def gaussian_rational_factor_list(f, u):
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

    coeff, factors = dmp_qq_i_factor(to_dom(f), u, QQ_I)
    return to_py(coeff), [(to_py(fac), int(k)) for fac, k in factors]


def clear_gaussian_denominators(f, u):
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
        return (int(p.x), int(p.y))

    common, g = dmp_clear_denoms(to_dom(f), u, QQ_I, ZZ_I, convert=True)
    # the common multiple is built from QQ_I.denom, which is a rational
    # integer embedded in ZZ_I; anything else is a contract violation
    if common.y:
        raise ValueError("common denominator is not a rational integer")
    return int(common.x), to_py(g)


def integral_factor_scales(f, u):
    def to_qq(p):
        if isinstance(p, list):
            return [to_qq(x) for x in p]
        re, im = p if isinstance(p, tuple) else (p, 0)
        return QQ_I(QQ(int(re)), QQ(int(im)))

    def to_zz(p):
        if isinstance(p, list):
            return [to_zz(x) for x in p]
        return ZZ_I(int(p[0]), int(p[1]))

    _, zz_factors = gaussian_factor_list(f, u)
    _, qq_factors = dmp_qq_i_factor(to_qq(f), u, QQ_I)
    if len(zz_factors) != len(qq_factors):
        raise ValueError("factor lists do not correspond")

    scales = []
    # dmp_zz_i_factor builds its list by rescaling the QQ_I factors in
    # place, so the i-th integral factor belongs to the i-th monic one
    for (zfac, k), (qfac, j) in zip(zz_factors, qq_factors):
        Z = dmp_convert(to_zz(zfac), u, ZZ_I, QQ_I)
        s = dmp_ground_LC(Z, u, QQ_I) / dmp_ground_LC(qfac, u, QQ_I)
        if int(k) != int(j) or dmp_mul_ground(qfac, s, u, QQ_I) != Z:
            raise ValueError("integral factor is not a rescaled QQ_I factor")
        scales.append(((Fraction(int(s.x.numerator), int(s.x.denominator)),
                        Fraction(int(s.y.numerator), int(s.y.denominator))),
                       int(k)))
    return scales
