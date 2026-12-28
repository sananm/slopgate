import xarray as xr
from xarray.core._typed_ops import DatasetOpsMixin
from xarray.core.comparison_masks import inequality_mask


def nan_split_mask(lhs_vars, rhs_vars, lhs_x, rhs_x, join="inner"):
    ne = inequality_mask(lhs_vars, rhs_vars, lhs_x, rhs_x, join=join)
    if isinstance(ne, str):
        return ne
    labels, masks = ne
    lhs = xr.Dataset(
        {name: ("x", [float(v) for v in vals]) for name, vals in lhs_vars.items()},
        coords={"x": list(lhs_x)},
    )
    rhs = xr.Dataset(
        {name: ("x", [float(v) for v in vals]) for name, vals in rhs_vars.items()},
        coords={"x": list(rhs_x)},
    )
    with xr.set_options(arithmetic_join=join):
        nan_ds = lhs._binary_op(rhs, lambda a, b: (a != a) | (b != b))
    out = {}
    for name, flags in masks.items():
        nan_flags = [bool(v) for v in nan_ds[name].values.tolist()]
        nan_labels = []
        value_labels = []
        for label, flag, is_nan in zip(labels, flags, nan_flags):
            if not flag:
                continue
            if is_nan:
                nan_labels.append(label)
            else:
                value_labels.append(label)
        out[name] = (nan_labels, value_labels)
    return out


def tolerance_disagreements(lhs_vars, rhs_vars, lhs_x, rhs_x, tol=0.0, join="inner"):
    ne = inequality_mask(lhs_vars, rhs_vars, lhs_x, rhs_x, join=join)
    if isinstance(ne, str):
        return ne
    labels, masks = ne
    lhs = xr.Dataset(
        {name: ("x", [float(v) for v in vals]) for name, vals in lhs_vars.items()},
        coords={"x": list(lhs_x)},
    )
    rhs = xr.Dataset(
        {name: ("x", [float(v) for v in vals]) for name, vals in rhs_vars.items()},
        coords={"x": list(rhs_x)},
    )
    threshold = float(tol)
    with xr.set_options(arithmetic_join=join):
        tol_ds = lhs._binary_op(rhs, lambda a, b: abs(a - b) > threshold)
        eq_ds = DatasetOpsMixin.__eq__(lhs, rhs)
    out = []
    for name, flags in masks.items():
        if name not in tol_ds.data_vars or name not in eq_ds.data_vars:
            continue
        tol_flags = [bool(v) for v in tol_ds[name].values.tolist()]
        for label, ne_flag, tol_flag in zip(labels, flags, tol_flags):
            if ne_flag != tol_flag:
                out.append((name, label, bool(ne_flag), tol_flag))
    return out


def missing_sides(lhs_vars, rhs_vars, lhs_x, rhs_x, join="inner"):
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
            coded = lhs._binary_op(rhs, lambda a, b: (a != a) * 1 + (b != b) * 2)
    except ValueError:
        return "ValueError"
    names = {(False, False): "none", (True, False): "lhs", (False, True): "rhs", (True, True): "both"}
    out = {}
    for name, var in coded.data_vars.items():
        # one-sided variables are evaluated as f(own_values, nan): the first
        # operand is the variable's own side, even when it came from rhs
        first_is_lhs = name in lhs_vars
        codes = []
        for code in var.values.tolist():
            first_nan = bool(int(code) & 1)
            second_nan = bool(int(code) & 2)
            if first_is_lhs:
                key = (first_nan, second_nan)
            else:
                key = (second_nan, first_nan)
            codes.append(names[key])
        out[name] = codes
    return out
