from sympy.abc import a, w, x, y, z
from sympy.polys.linear_block_structure import block_solutions
from sympy.polys.solvers import _solve_lin_sys_component, eqs_to_matrix, sympy_eqs_to_ring
from sympy.solvers.solvers import solve_linear_system


def augmented_rows(eqs, symbols):
    symbols = list(symbols)
    eqs_ring, R = sympy_eqs_to_ring(list(eqs), symbols)
    K = R.domain
    gens = list(R.gens)
    one_monom = R.one.monoms()[0]
    coeffs_list, rhs_list = [], []
    for eq in eqs_ring:
        d = dict(eq)
        rhs = d.pop(one_monom, K.zero)
        coeffs = {gens[m.index(1)]: c for m, c in d.items()}
        if not coeffs:
            if rhs:
                return None
            continue
        coeffs_list.append(coeffs)
        rhs_list.append(rhs)
    if not coeffs_list:
        return []
    M = eqs_to_matrix(coeffs_list, rhs_list, gens, K)
    return [tuple(str(K.to_sympy(v)) for v in row) for row in M.rep.to_ddm()]


def pivot_unknowns(eqs, symbols):
    symbols = list(symbols)
    eqs_ring, R = sympy_eqs_to_ring(list(eqs), symbols)
    K = R.domain
    gens = list(R.gens)
    one_monom = R.one.monoms()[0]
    coeffs_list, rhs_list = [], []
    for eq in eqs_ring:
        d = dict(eq)
        rhs = d.pop(one_monom, K.zero)
        coeffs = {gens[m.index(1)]: c for m, c in d.items()}
        if not coeffs:
            if rhs:
                return None
            continue
        coeffs_list.append(coeffs)
        rhs_list.append(rhs)
    if not coeffs_list:
        return []
    sol = _solve_lin_sys_component(coeffs_list, rhs_list, R)
    if sol is None:
        return None
    return [str(R.symbols[gens.index(k)]) for k in sorted(sol, key=gens.index)]


def block_matrix_solutions(eqs, symbols):
    symbols = list(symbols)
    eqs = list(eqs)
    per_block = block_solutions(eqs, symbols)
    if per_block is None:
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
    for block, expected in per_block:
        idxs = [names.index(nm) for nm in block]
        bgens = [gens[i] for i in idxs]
        sub = [(c, r) for c, r in parsed if next(iter(c)) in bgens]
        if not sub:
            out.append((block, (), expected == ()))
            continue
        M = eqs_to_matrix([c for c, _ in sub], [r for _, r in sub], bgens, K)
        bsyms = [R.symbols[i] for i in idxs]
        sol = solve_linear_system(M.to_Matrix(), *bsyms)
        if sol is None:
            return None
        pairs = tuple((str(s), str(sol[s])) for s in bsyms if s in sol)
        out.append((block, pairs, pairs == tuple(expected)))
    return out
