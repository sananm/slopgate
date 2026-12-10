import importlib

_mod = importlib.import_module('xarray.core.coord_merge_report')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'import xarray as xr\nfrom xarray.core.coord_attrs_preview import dropped_attr_keys\nfrom xarray.core.indexes import indexes_equal\nfrom xarray.structure.merge import _get_priority_vars_and_indexes, collect_from_coordinates\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run("shared_index_equality(xr.DataArray([1, 2], dims='x', coords={'x': [0, 1]}), xr.DataArray([3, 4], dims='x', coords={'x': [0, 1]})) == [('x', True)]") == 'True'

def test_call_1():
    assert _run("shared_index_equality(xr.DataArray([1, 2], dims='x', coords={'x': [0, 1]}), xr.DataArray([3, 4], dims='x', coords={'x': [0, 2]})) == [('x', False)]") == 'True'

def test_call_2():
    assert _run("shared_index_equality(xr.DataArray([1, 2], dims='x', coords={'x': [0, 1]}), xr.DataArray([3, 4], dims='x', coords=xr.Coordinates({'x': [5, 6]}, indexes={}))) == [('x', None)]") == 'True'

def test_call_3():
    assert _run("shared_index_equality(xr.DataArray([1, 2], dims='x', coords={'x': [0, 1], 'lab': 1}), xr.DataArray([3, 4], dims='x', coords={'x': [0, 1], 'lab': 2})) == [('x', True), ('lab', None)]") == 'True'

def test_call_4():
    assert _run("priority_variable_layout([{'t': xr.DataArray([1, 2], dims='t', coords={'t': [0, 1]})}, {}], 0) == {'t': (('t',), True, 'int64')}") == 'True'

def test_call_5():
    assert _run("priority_variable_layout([{}, {'v': xr.DataArray([1, 2], dims='t', coords={'t': [0, 1], 's': 5})}], 1) == {'t': (('t',), True, 'int64'), 's': ((), False, 'int64'), 'v': (('t',), False, 'int64')}") == 'True'

def test_call_6():
    assert _run("priority_variable_layout([{'x': ('x', [1.5, 2.5]), 'y': ('x', [1, 2])}], 0) == {'x': (('x',), True, 'float64'), 'y': (('x',), False, 'int64')}") == 'True'

def test_call_7():
    assert _run("priority_variable_layout([{'x': ('x', [1, 2])}], None) == {}") == 'True'

def test_call_8():
    assert _run("coord_merge_report(xr.DataArray([1, 2], dims='x', coords={'x': ('x', [0, 1], {'units': 'm', 'long_name': 'X'})}), xr.DataArray([3, 4], dims='x', coords={'x': ('x', [0, 1], {'units': 'km'})})) == [('x', True, True, ['units'])]") == 'True'

def test_call_9():
    assert _run("coord_merge_report(xr.DataArray([1, 2], dims='x', coords={'x': ('x', [0, 1], {'units': 'm'})}), xr.DataArray([3, 4], dims='x', coords=xr.Coordinates({'x': ('x', [5, 6], {'units': 'km'})}, indexes={}))) == [('x', None, True, [])]") == 'True'

def test_call_10():
    assert _run("coord_merge_report(xr.DataArray([1, 2], dims='x', coords={'x': [0, 1], 'lab': 1}), xr.DataArray([3, 4], dims='x', coords={'x': [0, 1], 'lab': 2})) == [('x', True, True, []), ('lab', None, False, [])]") == 'True'

def test_call_11():
    assert _run("coord_merge_report(xr.DataArray([1, 2], dims='x', coords={'x': [0, 1], 'p': 1}), xr.DataArray([3, 4], dims='x', coords={'x': [0, 1], 'q': 2}), reflexive=True) == [('x', True, True, []), ('q', None, True, []), ('p', None, True, [])]") == 'True'

def test_call_12():
    assert _run("coord_merge_report(xr.DataArray([1, 2], dims='x', coords={'x': [0, 1], 'lab': ((), 1, {'note': 'a'})}), xr.DataArray([3, 4], dims='x', coords={'x': [0, 1], 'lab': ((), 1, {'note': 'b'})})) == [('x', True, True, []), ('lab', None, True, ['note'])]") == 'True'
