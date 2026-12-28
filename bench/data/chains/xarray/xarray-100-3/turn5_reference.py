import math
import operator

import xarray as xr
from xarray.core.comparison_nan_audit import nan_split_mask
from xarray.core.dataset import Dataset


def reindex_fill_labels(target_vars, other_vars, target_x, other_x):
    try:
        target = xr.Dataset(
            {name: ("x", [float(v) for v in vals]) for name, vals in target_vars.items()},
            coords={"x": list(target_x)},
        )
        other = xr.Dataset(
            {name: ("x", [float(v) for v in vals]) for name, vals in other_vars.items()},
            coords={"x": list(other_x)},
        )
        # the in-place path maps the in-place operator to its non-inplace twin,
        # so it must be given operator.iadd, not operator.add
        Dataset._inplace_binary_op(target, other, operator.iadd)
    except ValueError:
        return "ValueError"
    other_labels = set(other_x)
    labels = [int(v) for v in target["x"].values.tolist()]
    out = {}
    for name, var in target.data_vars.items():
        before = [float(v) for v in target_vars[name]]
        filled = []
        for label, value, orig in zip(labels, var.values.tolist(), before):
            if math.isnan(value) and not math.isnan(orig) and label not in other_labels:
                filled.append(label)
        out[name] = filled
    return out


def inplace_vs_binary(target_vars, other_vars, target_x, other_x, join="inner"):
    try:
        target = xr.Dataset(
            {name: ("x", [float(v) for v in vals]) for name, vals in target_vars.items()},
            coords={"x": list(target_x)},
        )
        other = xr.Dataset(
            {name: ("x", [float(v) for v in vals]) for name, vals in other_vars.items()},
            coords={"x": list(other_x)},
        )
        regular = target._binary_op(other, operator.add, join=join)
        inplace = target.copy()
        inplace._inplace_binary_op(other, operator.iadd)
    except ValueError:
        return "ValueError"
    reg_labels = [int(v) for v in regular["x"].values.tolist()]
    tgt_labels = [int(v) for v in inplace["x"].values.tolist()]
    tgt_set = set(tgt_labels)
    out = []
    for name, var in inplace.data_vars.items():
        if name in regular.data_vars:
            reg_vals = dict(zip(reg_labels, regular[name].values.tolist()))
        else:
            reg_vals = {}
        for label, value in zip(tgt_labels, var.values.tolist()):
            if label not in reg_vals:
                out.append((name, label, "dropped"))
                continue
            other_value = reg_vals[label]
            if math.isnan(value) and math.isnan(other_value):
                continue
            if value != other_value:
                out.append((name, label, "differs"))
        for label in reg_labels:
            if label not in tgt_set and label in reg_vals:
                out.append((name, label, "extra"))
    return out


def inplace_nan_split(target_vars, other_vars, target_x, other_x, join="inner"):
    try:
        target = xr.Dataset(
            {name: ("x", [float(v) for v in vals]) for name, vals in target_vars.items()},
            coords={"x": list(target_x)},
        )
        other = xr.Dataset(
            {name: ("x", [float(v) for v in vals]) for name, vals in other_vars.items()},
            coords={"x": list(other_x)},
        )
        regular = target._binary_op(other, operator.add, join=join)
        inplace = target.copy()
        inplace._inplace_binary_op(other, operator.iadd)
    except ValueError:
        return "ValueError"
    inplace_vals = {name: var.values.tolist() for name, var in inplace.data_vars.items()}
    regular_vals = {name: var.values.tolist() for name, var in regular.data_vars.items()}
    inplace_x = [int(v) for v in inplace["x"].values.tolist()]
    regular_x = [int(v) for v in regular["x"].values.tolist()]
    return nan_split_mask(inplace_vals, regular_vals, inplace_x, regular_x, join=join)
