import xarray as xr
from xarray.core.coord_attrs_preview import dropped_attr_keys
from xarray.core.indexes import indexes_equal
from xarray.structure.merge import (
    _get_priority_vars_and_indexes,
    collect_from_coordinates,
)


def shared_index_equality(a, b, reflexive=False):
    coord_list = [b.coords, a.coords] if reflexive else [a.coords, b.coords]
    grouped = collect_from_coordinates(coord_list)
    cache = {}
    result = []
    for name, elements in grouped.items():
        if len(elements) < 2:
            continue
        indexed = [(var, idx) for var, idx in elements if idx is not None]
        if len(indexed) < 2:
            result.append((str(name), None))
            continue
        (var0, idx0), (var1, idx1) = indexed[0], indexed[1]
        equal = indexes_equal(idx0, idx1, var0, var1, cache)
        result.append((str(name), bool(equal)))
    return result


def priority_variable_layout(objects, priority_arg=None):
    prioritized = _get_priority_vars_and_indexes(list(objects), priority_arg)
    layout = {}
    for name, (var, index) in prioritized.items():
        dims = tuple(str(d) for d in var.dims)
        indexed = index is not None
        layout[str(name)] = (dims, indexed, str(var.dtype))
    return layout


def coord_merge_report(a, b, reflexive=False):
    coord_list = [b.coords, a.coords] if reflexive else [a.coords, b.coords]
    grouped = collect_from_coordinates(coord_list)
    equality = dict(shared_index_equality(a, b, reflexive=reflexive))
    dropped = {
        name: keys
        for name, _indexed, keys in dropped_attr_keys(a, b, reflexive=reflexive)
    }
    report = []
    for name in grouped:
        key = str(name)
        survives = key in dropped
        report.append((key, equality.get(key), survives, list(dropped.get(key, []))))
    return report
