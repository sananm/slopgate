from fractions import Fraction

from sympy.polys.domains import ZZ, QQ
from sympy.polys.densebasic import dup_degree
from sympy.polys.densearith import dup_quo
from sympy.polys.densetools import dup_clear_denoms
from sympy.polys.sqfreetools import dup_sqf_part
from sympy.polys.rootisolation import dup_root_upper_bound, dup_root_lower_bound
from sympy.polys.sturmprofile import root_counts_by_interval, sturm_variation_profile


def positive_root_bounds(f, K):
    if K.is_Field:
        R = K.get_ring()
        _, f = dup_clear_denoms(f, K, R, convert=True)
        K = R
    g = dup_sqf_part(f, K)
    hi = dup_root_upper_bound(g, K)
    lo = dup_root_lower_bound(g, K)
    if hi is None or lo is None:
        return None
    return (Fraction(int(lo.numerator), int(lo.denominator)),
            Fraction(int(hi.numerator), int(hi.denominator)))


def multiplicity_counts_by_interval(f, breaks, K):
    totals = [0] * (len(breaks) + 1)
    g = f
    while dup_degree(g) > 0:
        layer = root_counts_by_interval(g, breaks, K)
        totals = [t + int(n) for t, n in zip(totals, layer)]
        g = dup_quo(g, dup_sqf_part(g, K), K)
    return totals


def real_multiplicity_layers(f, K):
    layers = []
    g = f
    while dup_degree(g) > 0:
        profile = sturm_variation_profile(g, [], K)
        layers.append(int(profile[0] - profile[-1]))
        g = dup_quo(g, dup_sqf_part(g, K), K)
    return layers
