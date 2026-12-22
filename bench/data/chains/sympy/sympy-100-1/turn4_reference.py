from sympy import S, simplify
from sympy.abc import a, w, x, y, z
from sympy.polys.linear_augmented_form import block_matrix_solutions
from sympy.polys.solvers import eqs_to_matrix, sympy_eqs_to_ring
from sympy.solvers.solvers import denoms, minsolve_linear_system, solve_linear_system


def sparse_block_solutions(eqs, symbols, quick=False):
    symbols = list(symbols)
    eqs = list(eqs)
    general = block_matrix_solutions(eqs, symbols)
    if general is None:
        return None
    eqs_ring, R = sympy_eqs_to_ring(eqs, symbols)
    K = R.domain
    gens = list(R.gens)
    names = [str(s) for s in R.symbols]
    one_monom = R.one.monoms()[0]
    parsed = []
    for eq in eqs_ring:
        d = dict(eq)
        rhs = d.pop(one_monom, K.zero)
        coeffs = {gens[m.index(1)]: c for m, c in d.items()}
        if coeffs:
            parsed.append((coeffs, rhs))
    out = []
    for block, _, _ in general:
        idxs = [names.index(nm) for nm in block]
        bgens = [gens[i] for i in idxs]
        bsyms = [R.symbols[i] for i in idxs]
        sub = [(c, r) for c, r in parsed if next(iter(c)) in bgens]
        if not sub:
            out.append((block, tuple((nm, '0') for nm in block)))
            continue
        M = eqs_to_matrix([c for c, _ in sub], [r for _, r in sub], bgens, K).to_Matrix()
        part = minsolve_linear_system(M, *bsyms, quick=quick)
        if part is None:
            return None
        out.append((block, tuple((str(s), str(part.get(s, S.Zero))) for s in bsyms)))
    return out


def particular_solution_checks(eqs, symbols):
    symbols = list(symbols)
    eqs = list(eqs)
    general = block_matrix_solutions(eqs, symbols)
    if general is None:
        return None
    eqs_ring, R = sympy_eqs_to_ring(eqs, symbols)
    K = R.domain
    gens = list(R.gens)
    names = [str(s) for s in R.symbols]
    one_monom = R.one.monoms()[0]
    parsed = []
    for eq in eqs_ring:
        d = dict(eq)
        rhs = d.pop(one_monom, K.zero)
        coeffs = {gens[m.index(1)]: c for m, c in d.items()}
        if coeffs:
            parsed.append((coeffs, rhs))
    out = []
    for block, _, agrees in general:
        idxs = [names.index(nm) for nm in block]
        bgens = [gens[i] for i in idxs]
        bsyms = [R.symbols[i] for i in idxs]
        sub = [(c, r) for c, r in parsed if next(iter(c)) in bgens]
        if not sub:
            out.append((block, agrees, True, True))
            continue
        M = eqs_to_matrix([c for c, _ in sub], [r for _, r in sub], bgens, K).to_Matrix()
        gen_sol = solve_linear_system(M, *bsyms)
        if gen_sol is None:
            return None
        flags = []
        for mode in (True, False):
            part = minsolve_linear_system(M, *bsyms, quick=mode)
            full = {s: part.get(s, S.Zero) for s in bsyms}
            ok = all(simplify(gen_sol[s].subs(full) - full[s]) == 0 for s in gen_sol)
            flags.append(bool(ok))
        out.append((block, agrees, flags[0], flags[1]))
    return out


def block_singular_denominators(eqs, symbols):
    symbols = list(symbols)
    eqs = list(eqs)
    general = block_matrix_solutions(eqs, symbols)
    if general is None:
        return None
    eqs_ring, R = sympy_eqs_to_ring(eqs, symbols)
    K = R.domain
    gens = list(R.gens)
    names = [str(s) for s in R.symbols]
    one_monom = R.one.monoms()[0]
    unknowns = set(R.symbols)
    params = set()
    for e in eqs:
        params |= set(S(e).free_symbols) - unknowns
    params = sorted(params, key=str)
    parsed = []
    for eq in eqs_ring:
        d = dict(eq)
        rhs = d.pop(one_monom, K.zero)
        coeffs = {gens[m.index(1)]: c for m, c in d.items()}
        if coeffs:
            parsed.append((coeffs, rhs))
    out = []
    for block, _, _ in general:
        idxs = [names.index(nm) for nm in block]
        bgens = [gens[i] for i in idxs]
        bsyms = [R.symbols[i] for i in idxs]
        sub = [(c, r) for c, r in parsed if next(iter(c)) in bgens]
        if not sub or not params:
            out.append((block, ()))
            continue
        M = eqs_to_matrix([c for c, _ in sub], [r for _, r in sub], bgens, K).to_Matrix()
        sol = solve_linear_system(M, *bsyms)
        if sol is None:
            return None
        found = set()
        for s in bsyms:
            if s in sol:
                found |= {str(d) for d in denoms(sol[s], *params)}
        out.append((block, tuple(sorted(found))))
    return out
