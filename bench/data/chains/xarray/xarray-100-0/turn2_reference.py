import xarray as xr
from xarray.core.coord_arithmetic_preview import merged_coord_layout
from xarray.core.coordinates import create_coords_with_default_indexes


def coord_index_flags(a, b, reflexive=False):
    other = None if b is None else b.coords
    variables, indexes = a.coords._merge_raw(other, reflexive, compat="minimal")
    flags = []
    for name in variables:
        indexed = name in indexes
        flags.append((str(name), bool(indexed)))
    return flags


def default_index_map(coords):
    built = create_coords_with_default_indexes(coords)
    indexes = built.xindexes
    result = {}
    for name in built.variables:
        index = indexes.get(name)
        result[str(name)] = None if index is None else type(index).__name__
    return result


def planned_coord_layout(obj, coords, reflexive=False):
    built = create_coords_with_default_indexes(coords)
    other = xr.Dataset(coords=built)
    layout = merged_coord_layout(obj, other, reflexive=reflexive)
    _variables, indexes = obj.coords._merge_raw(
        other.coords, reflexive, compat="minimal"
    )
    indexed_names = {str(k) for k in indexes}
    planned = {}
    for name, (dims, units) in layout.items():
        planned[name] = (dims, units, name in indexed_names)
    return planned
