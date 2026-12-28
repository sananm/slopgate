import importlib

_mod = importlib.import_module('xarray.core.coord_arithmetic_preview')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'import xarray as xr\nfrom xarray.core.coordinates import Coordinates\nfrom xarray.structure.merge import merge_coordinates_without_align\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run("surviving_coord_names(xr.DataArray([1, 2], dims='x', coords={'x': [0, 1], 'lbl': ('x', ['a', 'b'])}), xr.DataArray([3, 4], dims='x', coords={'x': [0, 1], 'lbl': ('x', ['a', 'c'])})) == ['x']") == 'True'

def test_call_1():
    assert _run("surviving_coord_names(xr.DataArray([1, 2], dims='x', coords={'x': [0, 1], 'p': ('x', [5, 6])}), xr.DataArray([3, 4], dims='x', coords={'x': [0, 1], 'q': ('x', [7, 8])})) == ['x', 'p', 'q']") == 'True'

def test_call_2():
    assert _run("surviving_coord_names(xr.DataArray([1, 2], dims='x', coords={'x': [0, 1], 'p': ('x', [5, 6])}), xr.DataArray([3, 4], dims='x', coords={'x': [0, 1], 'q': ('x', [7, 8])}), reflexive=True) == ['x', 'q', 'p']") == 'True'

def test_call_3():
    assert _run("surviving_coord_names(xr.DataArray([1, 2], dims='x', coords={'x': [0, 1], 'p': ('x', [5, 6])}), None) == ['x', 'p']") == 'True'

def test_call_4():
    assert _run("surviving_coord_names(xr.DataArray([1, 2], dims='x', coords={'x': [0, 1], 'w': ('x', [float('nan'), 1.0])}), xr.DataArray([3, 4], dims='x', coords={'x': [0, 1], 'w': ('x', [float('nan'), 1.0])})) == ['x', 'w']") == 'True'

def test_call_5():
    assert _run("conflicting_coord_names(xr.DataArray([1, 2], dims='x', coords={'x': [0, 1], 'lbl': ('x', ['a', 'b']), 'k': 1}), xr.DataArray([3, 4], dims='x', coords={'x': [0, 1], 'lbl': ('x', ['a', 'c']), 'k': 2})) == ['k', 'lbl']") == 'True'

def test_call_6():
    assert _run("conflicting_coord_names(xr.DataArray([1, 2], dims='x', coords={'x': [0, 1], 't': 0}), xr.DataArray([3, 4], dims='x', coords={'x': [0, 1], 't': ('x', [0, 0])})) == []") == 'True'

def test_call_7():
    assert _run("conflicting_coord_names(xr.DataArray([1, 2], dims='x', coords={'x': [0, 1], 't': 0}), xr.DataArray([3, 4], dims='x', coords={'x': [0, 1], 't': ('x', [0, 1])})) == ['t']") == 'True'

def test_call_8():
    assert _run("conflicting_coord_names(xr.DataArray([1, 2], dims='x', coords={'x': [0, 1], 't': 0}), None) == []") == 'True'

def test_call_9():
    assert _run("merged_coord_layout(xr.DataArray([1, 2], dims='x', coords={'x': [0, 1], 't': ((), 0, {'units': 's'})}), xr.DataArray([3, 4], dims='x', coords={'x': [0, 1], 't': ('x', [0, 0], {'units': 'ms'})})) == {'x': (('x',), None), 't': (('x',), 's')}") == 'True'

def test_call_10():
    assert _run("merged_coord_layout(xr.DataArray([1, 2], dims='x', coords={'x': [0, 1], 't': ((), 0, {'units': 's'})}), xr.DataArray([3, 4], dims='x', coords={'x': [0, 1], 't': ('x', [0, 0], {'units': 'ms'})}), reflexive=True) == {'x': (('x',), None), 't': (('x',), 'ms')}") == 'True'

def test_call_11():
    assert _run("merged_coord_layout(xr.DataArray([1, 2], dims='x', coords={'x': ('x', [0, 1], {'units': 'm'})}), xr.DataArray([3, 4], dims='x', coords={'x': [0, 1]})) == {'x': (('x',), 'm')}") == 'True'

def test_call_12():
    assert _run("merged_coord_layout(xr.DataArray([1, 2], dims='x', coords={'x': ('x', [0, 1], {'units': 'm'})}), xr.DataArray([3, 4], dims='x', coords={'x': [0, 1]}), reflexive=True) == {'x': (('x',), None)}") == 'True'

def test_call_13():
    assert _run("merged_coord_layout(xr.DataArray([1, 2], dims='x', coords={'x': [0, 1], 'lbl': ('x', ['a', 'b'], {'units': 'u'})}), None) == {'x': (('x',), None), 'lbl': (('x',), 'u')}") == 'True'
