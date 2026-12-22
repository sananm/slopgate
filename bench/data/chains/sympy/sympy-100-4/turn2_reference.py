from sympy.polys.domains import ZZ_I
from sympy.polys.factortools import dmp_zz_i_factor
from sympy.polys.ground_content_normalize import (
    exact_ground_quotient, common_content)


def gaussian_factor_list(f, u):
    def to_dom(p):
        if isinstance(p, list):
            return [to_dom(x) for x in p]
        if isinstance(p, tuple):
            return ZZ_I(int(p[0]), int(p[1]))
        return ZZ_I(int(p), 0)

    def to_py(p):
        if isinstance(p, list):
            return [to_py(x) for x in p]
        return (int(p.x), int(p.y))

    coeff, factors = dmp_zz_i_factor(to_dom(f), u, ZZ_I)
    return to_py(coeff), [(to_py(fac), int(k)) for fac, k in factors]


def divide_by_rational_integer(f, c, u):
    def part(p, k):
        if isinstance(p, list):
            return [part(x, k) for x in p]
        if isinstance(p, tuple):
            return int(p[k])
        return int(p) if k == 0 else 0

    def join(a, b):
        if isinstance(a, list):
            return [join(x, y) for x, y in zip(a, b)]
        return (int(a), int(b))

    re = exact_ground_quotient(part(f, 0), c, u, "ZZ")
    im = exact_ground_quotient(part(f, 1), c, u, "ZZ")
    if re is None or im is None:
        return None
    return join(re, im)


def rational_integer_content(f, u):
    def part(p, k):
        if isinstance(p, list):
            return [part(x, k) for x in p]
        if isinstance(p, tuple):
            return int(p[k])
        return int(p) if k == 0 else 0

    def join(a, b):
        if isinstance(a, list):
            return [join(x, y) for x, y in zip(a, b)]
        return (int(a), int(b))

    g, re, im = common_content(part(f, 0), part(f, 1), u, "ZZ")
    return int(g), join(re, im)
