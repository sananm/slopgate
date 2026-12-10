from fractions import Fraction

from sympy.polys.domains import QQ, QQ_I
from sympy.polys.densebasic import dmp_degree_list
from sympy.polys.densearith import dup_mul
from sympy.polys.factortools import dup_factor_list_include
from sympy.polys.gaussian_factor_consistency import dispatched_factor_list


def multiplicity_groups(f):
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

    groups = {}
    # the coefficient is folded into the first factor only; with no
    # factors the routine returns the stripped ground polynomial
    for fac, k in dup_factor_list_include(to_dom(f), QQ_I):
        k = int(k)
        if k in groups:
            groups[k] = dup_mul(groups[k], fac, QQ_I)
        else:
            groups[k] = fac
    return [(k, to_py(groups[k])) for k in sorted(groups)]


def root_multiplicity(f, root):
    re, im = root if isinstance(root, tuple) else (root, 0)
    # dense lists are leading-coefficient first and the dispatcher returns
    # monic irreducibles, so x - r is stored as [1, -r]; x^j split off by
    # the terms-gcd step appears as [1, 0]
    one = (Fraction(1), Fraction(0))
    target = (-Fraction(re), -Fraction(im))
    coeff, factors = dispatched_factor_list(f, 0)
    if coeff == (Fraction(0), Fraction(0)):
        return None
    total = 0
    for fac, k in factors:
        if len(fac) == 2 and fac[0] == one and fac[1] == target:
            total += int(k)
    return total


def factor_degree_signature(f, u):
    coeff, factors = dispatched_factor_list(f, u)
    if coeff == (Fraction(0), Fraction(0)) or not factors:
        return []
    out = []
    for fac, k in factors:
        # main (outermost) variable first, as the dense layout nests them
        degs = dmp_degree_list(fac, u)
        out.append((tuple(int(d) for d in degs), int(k)))
    return out
