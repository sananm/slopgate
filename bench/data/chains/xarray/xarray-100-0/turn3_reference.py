import pandas as pd

from xarray.core.coord_index_preview import default_index_map
from xarray.core.coordinates import create_coords_with_default_indexes
from xarray.core.indexes import PandasIndex, create_default_index_implicit
from xarray.core.variable import as_variable


def implicit_index_variables(name, value):
    variable = as_variable(value, name=name, auto_convert=False)
    if variable.dims != (name,):
        return []
    variable = variable.to_index_variable()
    _index, index_vars = create_default_index_implicit(variable, None)
    specs = []
    for key, var in index_vars.items():
        dims = tuple(str(d) for d in var.dims)
        specs.append((str(key), dims, str(var.dtype)))
    return specs


def coord_index_layout(coords):
    classes = default_index_map(coords)
    built = create_coords_with_default_indexes(coords)
    layout = {}
    for name, var in built.variables.items():
        key = str(name)
        dims = tuple(str(d) for d in var.dims)
        layout[key] = (classes.get(key), dims, str(var.dtype))
    return layout


def pandas_dtype_mismatches(coords):
    mismatched = []
    for name, value in coords.items():
        variable = as_variable(value, name=name, auto_convert=False)
        if variable.dims != (name,):
            continue
        if isinstance(getattr(variable._data, "array", None), pd.MultiIndex):
            continue
        index = PandasIndex.from_variables({name: variable}, options={})
        if str(index.index.dtype) != str(index.coord_dtype):
            mismatched.append(str(name))
    return mismatched
