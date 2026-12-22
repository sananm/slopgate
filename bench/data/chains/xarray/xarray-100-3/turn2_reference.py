import operator

import xarray as xr
from xarray.core.arithmetic_attrs import conflicting_attrs


def chained_attrs(attrs_seq):
    attrs_seq = [dict(a) for a in attrs_seq]
    if not attrs_seq:
        return {}
    datasets = [xr.Dataset({"v": ("x", [1.0])}, attrs=a) for a in attrs_seq]
    result = datasets[0]
    for ds in datasets[1:]:
        result = result._binary_op(ds, operator.add)
    return dict(result.attrs)


def resurfaced_attrs(attrs_seq):
    attrs_seq = [dict(a) for a in attrs_seq]
    if len(attrs_seq) < 2:
        return []
    datasets = [xr.Dataset({"v": ("x", [1.0])}, attrs=a) for a in attrs_seq]
    result = datasets[0]
    for ds in datasets[1:]:
        result = result._binary_op(ds, operator.add)
    final = dict(result.attrs)
    out = []
    for key, index in conflicting_attrs(attrs_seq):
        if key in final:
            out.append((key, index, final[key]))
    return out


def equality_mask(lhs_vars, rhs_vars, lhs_x, rhs_x, join="inner"):
    lhs = xr.Dataset(
        {name: ("x", [float(v) for v in vals]) for name, vals in lhs_vars.items()},
        coords={"x": list(lhs_x)},
    )
    rhs = xr.Dataset(
        {name: ("x", [float(v) for v in vals]) for name, vals in rhs_vars.items()},
        coords={"x": list(rhs_x)},
    )
    try:
        with xr.set_options(arithmetic_join=join):
            result = lhs.__eq__(rhs)
    except ValueError:
        return "ValueError"
    return {
        name: [bool(v) for v in var.values.tolist()]
        for name, var in result.data_vars.items()
    }
