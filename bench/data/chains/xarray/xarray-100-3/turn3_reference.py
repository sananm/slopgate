import xarray as xr
from xarray.core._typed_ops import DatasetOpsMixin
from xarray.core.attr_propagation import equality_mask


def inequality_mask(lhs_vars, rhs_vars, lhs_x, rhs_x, join="inner"):
    try:
        lhs = xr.Dataset(
            {name: ("x", [float(v) for v in vals]) for name, vals in lhs_vars.items()},
            coords={"x": list(lhs_x)},
        )
        rhs = xr.Dataset(
            {name: ("x", [float(v) for v in vals]) for name, vals in rhs_vars.items()},
            coords={"x": list(rhs_x)},
        )
        with xr.set_options(arithmetic_join=join):
            result = DatasetOpsMixin.__ne__(lhs, rhs)
    except ValueError:
        return "ValueError"
    labels = [int(v) for v in result["x"].values.tolist()]
    masks = {
        name: [bool(v) for v in var.values.tolist()]
        for name, var in result.data_vars.items()
    }
    return (labels, masks)


def mask_complement_summary(lhs_vars, rhs_vars, lhs_x, rhs_x, join="inner"):
    eq = equality_mask(lhs_vars, rhs_vars, lhs_x, rhs_x, join=join)
    ne = inequality_mask(lhs_vars, rhs_vars, lhs_x, rhs_x, join=join)
    if isinstance(eq, str) or isinstance(ne, str):
        return "ValueError"
    _, ne_masks = ne
    summary = {}
    for name, eq_vals in eq.items():
        ne_vals = ne_masks.get(name)
        if ne_vals is None or len(ne_vals) != len(eq_vals):
            summary[name] = (int(sum(eq_vals)), 0, False)
            continue
        complementary = all(a != b for a, b in zip(eq_vals, ne_vals))
        summary[name] = (int(sum(eq_vals)), int(sum(ne_vals)), complementary)
    for name, ne_vals in ne_masks.items():
        if name not in summary:
            summary[name] = (0, int(sum(ne_vals)), False)
    return summary


def mismatch_positions(lhs_vars, rhs_vars, lhs_x, rhs_x, join="inner"):
    ne = inequality_mask(lhs_vars, rhs_vars, lhs_x, rhs_x, join=join)
    if isinstance(ne, str):
        return ne
    labels, masks = ne
    lhs_labels = set(lhs_x)
    rhs_labels = set(rhs_x)
    out = []
    for name, flags in masks.items():
        in_both = name in lhs_vars and name in rhs_vars
        for label, flag in zip(labels, flags):
            if not flag:
                continue
            if in_both and label in lhs_labels and label in rhs_labels:
                reason = "differs"
            else:
                reason = "missing"
            out.append((name, label, reason))
    return out
