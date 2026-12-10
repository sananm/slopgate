import xarray as xr
from xarray.core.coord_index_preview import coord_index_flags
from xarray.structure.merge import (
    MergeError,
    collect_from_coordinates,
    merge_attrs,
    merge_collected,
    merge_coordinates_without_align,
)


def merged_coord_attrs(a, b, combine_attrs="override", reflexive=False):
    coord_list = [b.coords, a.coords] if reflexive else [a.coords, b.coords]
    variables, _indexes = merge_coordinates_without_align(
        coord_list, compat="minimal", combine_attrs=combine_attrs
    )
    result = {}
    for name, var in variables.items():
        result[str(name)] = dict(var.attrs)
    return result


def combine_attrs_outcomes(a, b, name, reflexive=False):
    coord_list = [b.coords, a.coords] if reflexive else [a.coords, b.coords]
    grouped = collect_from_coordinates(coord_list)
    if name not in grouped:
        raise KeyError(name)
    subset = {name: grouped[name]}
    outcomes = {}
    for option in ("drop", "override", "no_conflicts", "drop_conflicts", "identical"):
        try:
            variables, _indexes = merge_collected(
                subset, None, compat="minimal", combine_attrs=option
            )
        except MergeError:
            outcomes[option] = None
            continue
        var = variables.get(name)
        outcomes[option] = None if var is None else dict(var.attrs)
    return outcomes


def dropped_attr_keys(a, b, reflexive=False):
    coord_list = [b.coords, a.coords] if reflexive else [a.coords, b.coords]
    grouped = {str(k): v for k, v in collect_from_coordinates(coord_list).items()}
    report = []
    for name, indexed in coord_index_flags(a, b, reflexive=reflexive):
        elements = grouped[name]
        if indexed:
            elements = [(var, idx) for var, idx in elements if idx is not None]
        attrs_list = [var.attrs for var, _idx in elements]
        kept = merge_attrs(attrs_list, combine_attrs="drop_conflicts") or {}
        seen = {key for attrs in attrs_list for key in attrs}
        report.append((name, indexed, sorted(str(k) for k in seen - set(kept))))
    return report
