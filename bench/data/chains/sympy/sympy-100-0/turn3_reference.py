from fractions import Fraction

from sympy.polys.domains import ZZ, QQ
from sympy.polys.densebasic import dup_degree
from sympy.polys.densetools import dup_diff
from sympy.polys.euclidtools import dup_gcd
from sympy.polys.sqfreetools import dup_sqf_list, dup_sqf_part
from sympy.polys.sturmprofile import sturm_variation_profile
from sympy.polys.rootmultiplicity import real_multiplicity_layers


def sqf_real_root_table(f, K):
    f = [K.convert(c) for c in f]
    _, factors = dup_sqf_list(f, K)
    table = []
    for g, i in factors:
        if dup_degree(dup_gcd(g, dup_diff(g, 1, K), K)) > 0:
            raise ValueError("factor of multiplicity %d is not square-free" % i)
        if dup_degree(dup_sqf_part(g, K)) != dup_degree(g):
            raise ValueError("square-free part changed factor degree")
        profile = sturm_variation_profile(g, [], K)
        table.append((int(i), int(dup_degree(g)), int(profile[0] - profile[-1])))
    layers = real_multiplicity_layers(f, K)
    for k, n in enumerate(layers):
        expected = sum(c for i, _, c in table if i >= k + 1)
        if int(n) != expected:
            raise ValueError("layer %d disagrees: %d != %d" % (k, n, expected))
    return table


def sqf_signature(f, K):
    f = [K.convert(c) for c in f]
    coeff, factors = dup_sqf_list(f, K, all=True)
    degrees = [int(dup_degree(g)) for g, _ in factors]
    if dup_degree(f) > 0:
        total = sum(i * dup_degree(g) for g, i in factors)
        if total != dup_degree(f):
            raise ValueError("square-free degrees do not add up")
    if K.is_Field:
        content = Fraction(int(coeff.numerator), int(coeff.denominator))
    else:
        content = int(coeff)
    return (content, degrees)


def derivative_shared_root_counts(f, orders, K):
    f = [K.convert(c) for c in f]
    s = dup_sqf_part(f, K)
    counts = []
    for m in orders:
        d = dup_diff(f, m, K)
        g = dup_gcd(s, d, K)
        profile = sturm_variation_profile(g, [], K)
        counts.append(int(profile[0] - profile[-1]))
    return counts
