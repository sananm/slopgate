import xarray as xr
from xarray.core.coordinates import Coordinates
from xarray.structure.merge import merge_coordinates_without_align


def surviving_coord_names(a, b, reflexive=False):
    if not isinstance(a.coords, Coordinates):
        raise TypeError("a must expose xarray coordinates")
    other = None if b is None else b.coords
    variables, _indexes = a.coords._merge_raw(other, reflexive, compat="minimal")
    names = []
    for name in variables:
        names.append(str(name))
    return names


def conflicting_coord_names(a, b):
    if b is None:
        return []
    variables, _indexes = a.coords._merge_raw(b.coords, False, compat="minimal")
    shared = [name for name in a.coords if name in b.coords]
    dropped = []
    for name in shared:
        if name not in variables:
            dropped.append(str(name))
    return sorted(dropped)


def merged_coord_layout(a, b, reflexive=False):
    if b is None:
        variables = dict(a.coords.variables)
    else:
        coord_list = [b.coords, a.coords] if reflexive else [a.coords, b.coords]
        variables, _indexes = merge_coordinates_without_align(
            coord_list, compat="minimal"
        )
    layout = {}
    for name, var in variables.items():
        dims = tuple(str(d) for d in var.dims)
        units = var.attrs.get("units")
        layout[str(name)] = (dims, None if units is None else str(units))
    return layout
