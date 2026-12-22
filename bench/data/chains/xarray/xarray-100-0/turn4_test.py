import importlib

_mod = importlib.import_module('xarray.core.coord_attrs_preview')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'import xarray as xr\nfrom xarray.core.coord_index_preview import coord_index_flags\nfrom xarray.structure.merge import MergeError, collect_from_coordinates, merge_attrs, merge_collected, merge_coordinates_without_align\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run('merged_coord_attrs(xr.DataArray([1, 2], dims="x", coords={"x": ("x", [0, 1], {"units": "m", "a": 1})}), xr.DataArray([3, 4], dims="x", coords={"x": ("x", [0, 1], {"units": "km", "b": 2})})) == {\'x\': {\'units\': \'m\', \'a\': 1}}') == 'True'

def test_call_1():
    assert _run('merged_coord_attrs(xr.DataArray([1, 2], dims="x", coords={"x": ("x", [0, 1], {"units": "m", "a": 1})}), xr.DataArray([3, 4], dims="x", coords={"x": ("x", [0, 1], {"units": "km", "b": 2})}), reflexive=True) == {\'x\': {\'units\': \'km\', \'b\': 2}}') == 'True'

def test_call_2():
    assert _run('merged_coord_attrs(xr.DataArray([1, 2], dims="x", coords={"x": ("x", [0, 1], {"units": "m", "a": 1})}), xr.DataArray([3, 4], dims="x", coords={"x": ("x", [0, 1], {"units": "km", "b": 2})}), combine_attrs="drop_conflicts") == {\'x\': {\'a\': 1, \'b\': 2}}') == 'True'

def test_call_3():
    assert _run('merged_coord_attrs(xr.DataArray([1, 2], dims="x", coords={"x": ("x", [0, 1], {"units": "m", "a": 1})}), xr.DataArray([3, 4], dims="x", coords={"x": ("x", [0, 1], {"units": "km", "b": 2})}), combine_attrs="drop") == {\'x\': {}}') == 'True'

def test_call_4():
    assert _run('merged_coord_attrs(xr.DataArray([1], dims="x", coords={"t": ((), 0, {"units": "s"})}), xr.DataArray([2], dims="x", coords={"t": ((), 0, {"long_name": "time"})}), combine_attrs="no_conflicts") == {\'t\': {\'units\': \'s\', \'long_name\': \'time\'}}') == 'True'

def test_call_5():
    assert _run('merged_coord_attrs(xr.DataArray([1], dims="x", coords={"t": ((), 0, {"units": "s"})}), xr.DataArray([2], dims="x", coords={"t": ((), 1, {"units": "s"})}), combine_attrs="identical") == {}') == 'True'

def test_call_6():
    assert _run('merged_coord_attrs(xr.DataArray([1, 2], dims="x", coords={"x": ("x", [0, 1], {"units": "m", "a": 1})}), xr.Dataset(coords=xr.Coordinates({"x": ("x", [0, 1], {"b": 2})}, indexes={})), reflexive=True) == {\'x\': {\'units\': \'m\', \'a\': 1}}') == 'True'

def test_call_7():
    assert _run('combine_attrs_outcomes(xr.DataArray([1, 2], dims="x", coords={"x": ("x", [0, 1], {"units": "m", "a": 1})}), xr.DataArray([3, 4], dims="x", coords={"x": ("x", [0, 1], {"units": "km", "b": 2})}), "x") == {\'drop\': {}, \'override\': {\'units\': \'m\', \'a\': 1}, \'no_conflicts\': None, \'drop_conflicts\': {\'a\': 1, \'b\': 2}, \'identical\': None}') == 'True'

def test_call_8():
    assert _run('combine_attrs_outcomes(xr.DataArray([1, 2], dims="x", coords={"x": ("x", [0, 1], {"units": "m"})}), xr.DataArray([3, 4], dims="x", coords={"x": ("x", [0, 1], {"units": "m"})}), "x") == {\'drop\': {}, \'override\': {\'units\': \'m\'}, \'no_conflicts\': {\'units\': \'m\'}, \'drop_conflicts\': {\'units\': \'m\'}, \'identical\': {\'units\': \'m\'}}') == 'True'

def test_call_9():
    assert _run('combine_attrs_outcomes(xr.DataArray([1], dims="x", coords={"t": ((), 0, {"units": "s"})}), xr.DataArray([2], dims="x", coords={"t": ((), 1, {"units": "s"})}), "t") == {\'drop\': None, \'override\': None, \'no_conflicts\': None, \'drop_conflicts\': None, \'identical\': None}') == 'True'

def test_call_10():
    assert _run('dropped_attr_keys(xr.DataArray([1, 2], dims="x", coords={"x": ("x", [0, 1], {"units": "m", "a": 1}), "t": ((), 0, {"units": "s"})}), xr.DataArray([3, 4], dims="x", coords={"x": ("x", [0, 1], {"units": "km", "a": 1}), "t": ((), 0, {"units": "h"})})) == [(\'x\', True, [\'units\']), (\'t\', False, [\'units\'])]') == 'True'

def test_call_11():
    assert _run('dropped_attr_keys(xr.DataArray([1, 2], dims="x", coords={"x": [0, 1], "t": 0}), xr.DataArray([3, 4], dims="x", coords={"x": [0, 1], "t": 1})) == [(\'x\', True, [])]') == 'True'

def test_call_12():
    assert _run('dropped_attr_keys(xr.DataArray([1, 2], dims="x", coords={"x": ("x", [0, 1], {"units": "m"})}), xr.Dataset(coords=xr.Coordinates({"x": ("x", [0, 1], {"units": "km"})}, indexes={}))) == [(\'x\', True, [])]') == 'True'
