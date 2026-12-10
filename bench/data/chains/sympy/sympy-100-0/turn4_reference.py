from fractions import Fraction

from sympy.polys.domains import ZZ, QQ
from sympy.polys.densebasic import dup_degree, dup_LC, dup_strip
from sympy.polys.densearith import dup_mul, dup_pow, dup_mul_ground
from sympy.polys.densetools import dup_diff
from sympy.polys.euclidtools import dup_inner_gcd
from sympy.polys.sqfreetools import dup_sqf_list, dup_sqf_list_include, dup_sqf_part
from sympy.polys.sqfsignature import derivative_shared_root_counts


def folded_content(f, K):
    f = [K.convert(c) for c in f]
    coeff, factors = dup_sqf_list(f, K)
    included = dup_sqf_list_include(f, K)
    head, i = included[0]
    if i != 1:
        raise ValueError("content entry must have multiplicity 1")
    folded = bool(factors) and factors[0][1] == 1
    if folded:
        if head != dup_mul_ground(factors[0][0], coeff, K) or included[1:] != factors[1:]:
            raise ValueError("folded content does not match plain decomposition")
    else:
        if head != dup_strip([coeff]) or included[1:] != factors:
            raise ValueError("separate content does not match plain decomposition")
    if K.is_Field:
        content = Fraction(int(coeff.numerator), int(coeff.denominator))
    else:
        content = int(coeff)
    return (content, folded)


def rebuild_from_sqf(f, K):
    f = dup_strip([K.convert(c) for c in f])
    included = dup_sqf_list_include(f, K)
    product = [K.one]
    rows = []
    for g, i in included:
        product = dup_mul(product, dup_pow(g, i, K), K)
        deg = dup_degree(g)
        deg = int(deg) if deg >= 0 else -1
        lc = dup_LC(g, K)
        if K.is_Field:
            lc = Fraction(int(lc.numerator), int(lc.denominator))
        else:
            lc = int(lc)
        rows.append((deg, int(i), lc))
    if product != f:
        raise ValueError("square-free factors do not rebuild f")
    return rows


def cofactor_root_split(f, orders, K):
    f = [K.convert(c) for c in f]
    s = dup_sqf_part(f, K)
    shared = derivative_shared_root_counts(f, orders, K)
    rows = []
    for m, n in zip(orders, shared):
        d = dup_diff(f, m, K)
        h, cff, cfg = dup_inner_gcd(s, d, K)
        if dup_mul(h, cff, K) != s or dup_mul(h, cfg, K) != d:
            raise ValueError("gcd cofactors do not rebuild their inputs")
        dh, dc = dup_degree(h), dup_degree(cff)
        rows.append((int(n), int(dh) if dh >= 0 else -1, int(dc) if dc >= 0 else -1))
    return rows
