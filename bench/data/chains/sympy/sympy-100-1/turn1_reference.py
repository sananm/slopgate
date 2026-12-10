from sympy.abc import a, x, y, z
from sympy.polys.rings import PolyElement
from sympy.polys.solvers import solve_lin_sys, sympy_eqs_to_ring


def solve_linear_exprs(eqs, symbols):
    symbols = list(symbols)
    eqs_ring, R = sympy_eqs_to_ring(list(eqs), symbols)
    sol = solve_lin_sys(eqs_ring, R, _raw=False)
    if sol is None:
        return None
    order = {s: i for i, s in enumerate(symbols)}
    pairs = []
    for sym in sorted(sol, key=lambda s: order[s]):
        pairs.append((str(sym), str(sol[sym])))
    return pairs


def parametric_unknowns(eqs, symbols):
    symbols = list(symbols)
    eqs_ring, R = sympy_eqs_to_ring(list(eqs), symbols)
    sol = solve_lin_sys(eqs_ring, R, _raw=True)
    if sol is None:
        return None
    gens = list(R.gens)
    solved = {gens.index(k) for k in sol}
    free = []
    for i, s in enumerate(R.symbols):
        if i not in solved:
            free.append(str(s))
    return free


def linear_dependence_table(eqs, symbols):
    symbols = list(symbols)
    eqs_ring, R = sympy_eqs_to_ring(list(eqs), symbols)
    sol = solve_lin_sys(eqs_ring, R, _raw=True)
    if sol is None:
        return None
    K = R.domain
    gens = list(R.gens)
    rows = []
    for key in sorted(sol, key=gens.index):
        idx = gens.index(key)
        val = sol[key]
        const = K.zero
        deps = []
        if isinstance(val, PolyElement):
            for monom, coeff in val.items():
                if sum(monom) == 0:
                    const = coeff
                else:
                    deps.append((monom.index(1), coeff))
            deps.sort(key=lambda t: t[0])
        else:
            const = val
        dep_strs = tuple((str(R.symbols[j]), str(K.to_sympy(c))) for j, c in deps)
        rows.append((str(R.symbols[idx]), str(K.to_sympy(const)), dep_strs))
    return rows
