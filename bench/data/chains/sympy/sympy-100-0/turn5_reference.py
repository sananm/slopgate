from fractions import Fraction

from sympy.polys.domains import ZZ, QQ
from sympy.polys.densebasic import dup_degree
from sympy.polys.densearith import dup_mul, dup_exquo_ground
from sympy.polys.sqfreetools import dup_sqf_list_include, dup_sqf_p
from sympy.polys.sqfcontent import folded_content


def sqf_factor_shape(f, K):
    f = [K.convert(c) for c in f]
    _, folded = folded_content(f, K)
    included = dup_sqf_list_include(f, K)
    if folded != (dup_degree(included[0][0]) > 0):
        raise ValueError("content placement disagrees with folded-content report")
    rows = []
    for g, i in included:
        if not dup_sqf_p(g, K):
            raise ValueError("entry of multiplicity %d is not square-free" % i)
        d = dup_degree(g)
        rows.append((int(i), int(d) if d >= 0 else -1))
    return rows


def sqf_layer_degrees(f, K):
    f = [K.convert(c) for c in f]
    _, folded = folded_content(f, K)
    included = dup_sqf_list_include(f, K)
    factors = included if folded else included[1:]
    if not factors:
        return []
    top = max(i for _, i in factors)
    degrees = []
    for k in range(1, top + 1):
        layer = [K.one]
        for g, i in factors:
            if i >= k:
                layer = dup_mul(layer, g, K)
        if not dup_sqf_p(layer, K):
            raise ValueError("layer %d is not square-free" % k)
        degrees.append(int(dup_degree(layer)))
    return degrees


def unfolded_head(f, K):
    f = [K.convert(c) for c in f]
    content, folded = folded_content(f, K)
    if not folded:
        return (content, [])
    head = dup_sqf_list_include(f, K)[0][0]
    g = dup_exquo_ground(head, K.convert(content), K)
    if not dup_sqf_p(g, K):
        raise ValueError("multiplicity-one factor is not square-free")
    if K.is_Field:
        coeffs = [Fraction(int(c.numerator), int(c.denominator)) for c in g]
    else:
        coeffs = [int(c) for c in g]
    return (content, coeffs)
