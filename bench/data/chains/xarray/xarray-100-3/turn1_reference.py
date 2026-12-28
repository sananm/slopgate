import xarray as xr
from xarray.structure.merge import merge_attrs


def conflicting_attrs(attrs_seq):
    attrs_seq = list(attrs_seq)
    if len(attrs_seq) < 2:
        return []
    dropped = []
    previous = merge_attrs(attrs_seq[:1], "drop_conflicts") or {}
    for index in range(1, len(attrs_seq)):
        current = merge_attrs(attrs_seq[: index + 1], "drop_conflicts") or {}
        for key in previous:
            if key not in current:
                dropped.append((key, index))
        previous = current
    return dropped


def attr_conflict_report(lhs_vars, rhs_vars, join="inner"):
    lhs = xr.Dataset({name: ("x", [1.0, 2.0], dict(attrs)) for name, attrs in lhs_vars.items()})
    rhs = xr.Dataset({name: ("x", [1.0, 2.0], dict(attrs)) for name, attrs in rhs_vars.items()})
    with xr.set_options(arithmetic_join=join):
        result = lhs + rhs
    report = {}
    for name, var in result.data_vars.items():
        seen = []
        for source in (lhs_vars.get(name, {}), rhs_vars.get(name, {})):
            for key in source:
                if key not in seen:
                    seen.append(key)
        report[name] = [key for key in seen if key not in var.attrs]
    return report


def inplace_attr_outcome(target_vars, other_vars, dataset_attrs=None, keep_attrs=None):
    target = xr.Dataset(
        {name: ("x", [1.0, 2.0], dict(attrs)) for name, attrs in target_vars.items()},
        attrs=dict(dataset_attrs or {}),
    )
    other = xr.Dataset({name: ("x", [1.0, 2.0], dict(attrs)) for name, attrs in other_vars.items()})
    options = {} if keep_attrs is None else {"keep_attrs": keep_attrs}
    try:
        with xr.set_options(**options):
            target += other
    except (TypeError, ValueError) as err:
        return type(err).__name__
    var_attrs = {name: dict(var.attrs) for name, var in target.data_vars.items()}
    return (dict(target.attrs), var_attrs)
