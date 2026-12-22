from sympy.abc import a, w, x, y, z
from sympy.polys.linear_ring_solutions import parametric_unknowns
from sympy.polys.solvers import _solve_lin_sys, sympy_eqs_to_ring
from sympy.utilities.iterables import connected_components


def independent_blocks(eqs, symbols):
    symbols = list(symbols)
    eqs = list(eqs)
    if parametric_unknowns(eqs, symbols) is None:
        return None
    eqs_ring, R = sympy_eqs_to_ring(eqs, symbols)
    n = len(R.gens)
    edges = []
    for eq in eqs_ring:
        idxs = [monom.index(1) for monom in dict(eq) if sum(monom) == 1]
        edges.extend(zip(idxs[:-1], idxs[1:]))
    comps = connected_components((list(range(n)), edges))
    comps = sorted((sorted(c) for c in comps), key=lambda c: c[0])
    return [tuple(str(R.symbols[i]) for i in c) for c in comps]


def block_solutions(eqs, symbols):
    symbols = list(symbols)
    eqs = list(eqs)
    blocks = independent_blocks(eqs, symbols)
    if blocks is None:
        return None
    eqs_ring, R = sympy_eqs_to_ring(eqs, symbols)
    gens = list(R.gens)
    names = [str(s) for s in R.symbols]
    one_monom = R.one.monoms()[0]
    parsed = []
    for eq in eqs_ring:
        d = dict(eq)
        rhs = d.pop(one_monom, R.domain.zero)
        coeffs = {gens[m.index(1)]: c for m, c in d.items()}
        if coeffs:
            parsed.append((coeffs, rhs))

    def to_sympy(v):
        conv = getattr(v, 'as_expr', None)
        return conv() if conv else R.domain.to_sympy(v)

    result = []
    for block in blocks:
        members = {gens[names.index(nm)] for nm in block}
        sub = [(c, r) for c, r in parsed if next(iter(c)) in members]
        if not sub:
            result.append((block, ()))
            continue
        sol = _solve_lin_sys([c for c, _ in sub], [r for _, r in sub], R)
        if sol is None:
            return None
        keys = sorted((k for k in sol if k in members), key=gens.index)
        pairs = tuple((names[gens.index(k)], str(to_sympy(sol[k]))) for k in keys)
        result.append((block, pairs))
    return result


def block_freedom(eqs, symbols):
    symbols = list(symbols)
    eqs = list(eqs)
    free = parametric_unknowns(eqs, symbols)
    if free is None:
        return None
    blocks = independent_blocks(eqs, symbols)
    free_set = set(free)
    out = []
    for block in blocks:
        out.append((block, tuple(nm for nm in block if nm in free_set)))
    return out
