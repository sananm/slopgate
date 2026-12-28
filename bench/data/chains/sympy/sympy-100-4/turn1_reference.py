from fractions import Fraction

from sympy.polys.domains import ZZ, QQ
from sympy.polys.densebasic import dmp_zero_p
from sympy.polys.densearith import dmp_quo_ground, dmp_mul_ground
from sympy.polys.densetools import (
    dmp_ground_content, dmp_ground_primitive, dmp_ground_extract)


def split_content(f, u, domain):
    K = QQ if domain == "QQ" else ZZ

    def to_dom(p):
        if isinstance(p, list):
            return [to_dom(x) for x in p]
        return K(p.numerator, p.denominator) if K == QQ else K(int(p))

    def to_py(p):
        if isinstance(p, list):
            return [to_py(x) for x in p]
        if K == QQ:
            return Fraction(int(p.numerator), int(p.denominator))
        return int(p)

    F = to_dom(f)
    cont, prim = dmp_ground_primitive(F, u, K)
    # sanity: content agrees with the standalone content routine
    assert cont == dmp_ground_content(F, u, K)
    return to_py(cont), to_py(prim)


def common_content(f, g, u, domain):
    K = QQ if domain == "QQ" else ZZ

    def to_dom(p):
        if isinstance(p, list):
            return [to_dom(x) for x in p]
        return K(p.numerator, p.denominator) if K == QQ else K(int(p))

    def to_py(p):
        if isinstance(p, list):
            return [to_py(x) for x in p]
        if K == QQ:
            return Fraction(int(p.numerator), int(p.denominator))
        return int(p)

    F, G = to_dom(f), to_dom(g)
    if dmp_zero_p(F, u) and dmp_zero_p(G, u):
        return to_py(K.zero), to_py(F), to_py(G)
    gcd, F2, G2 = dmp_ground_extract(F, G, u, K)
    return to_py(gcd), to_py(F2), to_py(G2)


def exact_ground_quotient(f, c, u, domain):
    K = QQ if domain == "QQ" else ZZ

    def to_dom(p):
        if isinstance(p, list):
            return [to_dom(x) for x in p]
        return K(p.numerator, p.denominator) if K == QQ else K(int(p))

    def to_py(p):
        if isinstance(p, list):
            return [to_py(x) for x in p]
        if K == QQ:
            return Fraction(int(p.numerator), int(p.denominator))
        return int(p)

    F = to_dom(f)
    C = to_dom(c)
    if not C:
        return None
    Q = dmp_quo_ground(F, C, u, K)
    # over ZZ the quotient floors silently; verify by multiplying back
    if dmp_mul_ground(Q, C, u, K) != F:
        return None
    return to_py(Q)
