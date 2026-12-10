from sympy.polys.domains import ZZ, QQ
from sympy.polys.densebasic import dup_LC, dup_degree, dup_convert
from sympy.polys.densetools import dup_integrate, dup_eval, dup_sign_variations
from sympy.polys.rootisolation import dup_sturm, dup_count_real_roots


def sturm_variation_profile(f, points, K):
    if dup_degree(f) <= 0:
        return [0] * (len(points) + 2)
    if not K.is_Field:
        F = K.get_field()
        f = dup_convert(f, K, F)
        K = F
    sturm = dup_sturm(f, K)
    profile = [dup_sign_variations([dup_LC(s, K) * (-1)**dup_degree(s) for s in sturm], K)]
    for a in points:
        profile.append(dup_sign_variations([dup_eval(s, K.convert(a), K) for s in sturm], K))
    profile.append(dup_sign_variations([dup_LC(s, K) for s in sturm], K))
    return [int(v) for v in profile]


def antiderivative_root_counts(f, orders, K):
    if not K.is_Field:
        F = K.get_field()
        f = dup_convert(f, K, F)
        K = F
    counts = []
    for m in orders:
        g = dup_integrate(f, m, K)
        counts.append(int(dup_count_real_roots(g, K)))
    return counts


def root_counts_by_interval(f, breaks, K):
    bounds = [None] + list(breaks) + [None]
    positive_degree = dup_degree(f) > 0
    counts = []
    for lo, hi in zip(bounds[:-1], bounds[1:]):
        n = dup_count_real_roots(f, K, inf=lo, sup=hi)
        if lo is not None and positive_degree and not dup_eval(f, K.convert(lo), K):
            n -= 1
        counts.append(int(n))
    return counts
