from sympy import S, solve
from sympy.abc import a, b, x, y, z
from sympy.polys.linear_augmented_form import block_matrix_solutions
from sympy.polys.linear_sparse_solutions import block_singular_denominators
from sympy.simplify.radsimp import denom, fraction


def block_value_fractions(eqs, symbols):
    symbols = list(symbols)
    eqs = list(eqs)
    general = block_matrix_solutions(eqs, symbols)
    if general is None:
        return None
    out = []
    for block, pairs, _ in general:
        rows = []
        for name, val in pairs:
            num, den = fraction(S(val))
            rows.append((name, str(num), str(den)))
        out.append((block, tuple(rows)))
    return out


def singular_parameter_values(eqs, symbols):
    symbols = list(symbols)
    eqs = list(eqs)
    per_block = block_singular_denominators(eqs, symbols)
    if per_block is None:
        return None
    out = []
    for block, factors in per_block:
        found = set()
        for f in factors:
            expr = S(f)
            for p in sorted(expr.free_symbols, key=str):
                for v in solve(expr, p):
                    found.add((str(p), str(v)))
        out.append((block, tuple(sorted(found))))
    return out


def regular_at_point(eqs, symbols, point):
    symbols = list(symbols)
    eqs = list(eqs)
    general = block_matrix_solutions(eqs, symbols)
    if general is None:
        return None
    subs = {S(k): S(v) for k, v in dict(point).items()}
    out = []
    for block, pairs, _ in general:
        ok = True
        for _, val in pairs:
            d = denom(S(val)).subs(subs)
            if d == 0:
                ok = False
                break
        out.append((block, ok))
    return out
