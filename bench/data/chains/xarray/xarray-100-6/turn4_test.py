import importlib

_mod = importlib.import_module('xarray.plot.legend_inference')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'from collections.abc import Hashable\nimport numpy as np\nimport xarray as xr\nfrom xarray.plot.dataarray_plot import _infer_line_data, line\nfrom xarray.plot.facetgrid import FacetGrid\nfrom xarray.plot.legend_layout import legend_margin\nfrom xarray.plot.utils import label_from_attrs\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run("line_roles(xr.DataArray(np.arange(24.0).reshape(2, 3, 4), dims=('run', 'site', 'time'), coords={'run': [1, 2], 'site': ('site', ['a', 'b', 'c'], {'long_name': 'Station'}), 'time': [0, 1, 2, 3]}, name='temp', attrs={'units': 'K'}).isel(run=0), x='time')  # -> ('time', 'temp', ('time', 'site'), 'site', 'Station')") == "('time', 'temp', ('time', 'site'), 'site', 'Station')"

def test_call_1():
    assert _run("line_roles(xr.DataArray(np.arange(24.0).reshape(2, 3, 4), dims=('run', 'site', 'time'), coords={'run': [1, 2], 'site': ('site', ['a', 'b', 'c'], {'long_name': 'Station'}), 'time': [0, 1, 2, 3]}, name='temp', attrs={'units': 'K'}).isel(run=0), hue='site')  # -> ('time', 'temp', ('time', 'site'), 'site', 'Station')") == "('time', 'temp', ('time', 'site'), 'site', 'Station')"

def test_call_2():
    assert _run("line_roles(xr.DataArray(np.arange(24.0).reshape(2, 3, 4), dims=('run', 'site', 'time'), coords={'run': [1, 2], 'site': ('site', ['a', 'b', 'c'], {'long_name': 'Station'}), 'time': [0, 1, 2, 3]}, name='temp', attrs={'units': 'K'}).isel(run=0), y='time')  # -> ('temp', 'time', ('time', 'site'), 'site', 'Station')") == "('temp', 'time', ('time', 'site'), 'site', 'Station')"

def test_call_3():
    assert _run("line_roles(xr.DataArray(np.arange(24.0).reshape(2, 3, 4), dims=('run', 'site', 'time'), coords={'run': [1, 2], 'site': ('site', ['a', 'b', 'c'], {'long_name': 'Station'}), 'time': [0, 1, 2, 3]}, name='temp', attrs={'units': 'K'}).isel(time=0), x='site')  # -> ('site', 'temp', ('site', 'run'), 'run', 'run')") == "('site', 'temp', ('site', 'run'), 'run', 'run')"

def test_call_4():
    assert _run("line_roles(xr.DataArray(np.arange(24.0).reshape(2, 3, 4), dims=('run', 'site', 'time'), coords={'run': [1, 2], 'site': ('site', ['a', 'b', 'c'], {'long_name': 'Station'}), 'time': [0, 1, 2, 3]}, name='temp', attrs={'units': 'K'}).isel(time=0), x='run')  # -> ('run', 'temp', ('run', 'site'), 'site', 'Station')") == "('run', 'temp', ('run', 'site'), 'site', 'Station')"

def test_call_5():
    assert _run("line_roles(xr.DataArray(np.arange(24.0).reshape(2, 3, 4), dims=('run', 'site', 'time'), coords={'run': [1, 2], 'site': ('site', ['a', 'b', 'c'], {'long_name': 'Station'}), 'time': [0, 1, 2, 3]}, name='temp', attrs={'units': 'K'}).isel(run=0, site=0))  # -> ('time', 'temp', ('time',), None, '')") == "('time', 'temp', ('time',), None, '')"

def test_call_6():
    assert _run("left_labels(xr.DataArray(np.arange(24.0).reshape(2, 3, 4), dims=('run', 'site', 'time'), coords={'run': [1, 2], 'site': ('site', ['a', 'b', 'c'], {'long_name': 'Station'}), 'time': [0, 1, 2, 3]}, name='temp', attrs={'units': 'K'}), 'time', col='site', col_wrap=2)  # -> [('site = a', 'temp [K]'), ('site = c', 'temp [K]')]") == "[('site = a', 'temp [K]'), ('site = c', 'temp [K]')]"

def test_call_7():
    assert _run("left_labels(xr.DataArray(np.arange(24.0).reshape(2, 3, 4), dims=('run', 'site', 'time'), coords={'run': [1, 2], 'site': ('site', ['a', 'b', 'c'], {'long_name': 'Station'}), 'time': [0, 1, 2, 3]}, name='temp', attrs={'units': 'K'}), 'time', col='site', row='run')  # -> [('site = a', 'temp [K]'), ('', 'temp [K]')]") == "[('site = a', 'temp [K]'), ('', 'temp [K]')]"

def test_call_8():
    assert _run("left_labels(xr.DataArray(np.arange(24.0).reshape(2, 3, 4), dims=('run', 'site', 'time'), coords={'run': [1, 2], 'site': ('site', ['a', 'b', 'c'], {'long_name': 'Station'}), 'time': [0, 1, 2, 3]}, name='temp', attrs={'units': 'K'}).isel(site=0), 'time', row='run')  # -> [('run = 1', 'temp [K]'), ('run = 2', 'temp [K]')]") == "[('run = 1', 'temp [K]'), ('run = 2', 'temp [K]')]"

def test_call_9():
    assert _run("legend_room(xr.DataArray(np.arange(24.0).reshape(2, 3, 4), dims=('run', 'site', 'time'), coords={'run': [1, 2], 'site': ('site', ['a', 'b', 'c'], {'long_name': 'Station'}), 'time': [0, 1, 2, 3]}, name='temp', attrs={'units': 'K'}), 'time', col='run')  # -> (True, 0.02, True)") == '(True, 0.02, True)'

def test_call_10():
    assert _run("legend_room(xr.DataArray(np.arange(24.0).reshape(2, 3, 4), dims=('run', 'site', 'time'), coords={'run': [1, 2], 'site': ('site', ['a', 'b', 'c'], {'long_name': 'Station'}), 'time': [0, 1, 2, 3]}, name='temp', attrs={'units': 'K'}), 'time', col='run', title='A much longer custom legend title')  # -> (True, 0.02, True)") == '(True, 0.02, True)'

def test_call_11():
    assert _run("legend_room(xr.DataArray(np.arange(24.0).reshape(2, 3, 4), dims=('run', 'site', 'time'), coords={'run': [1, 2], 'site': ('site', ['a', 'b', 'c'], {'long_name': 'Station'}), 'time': [0, 1, 2, 3]}, name='temp', attrs={'units': 'K'}).isel(run=0), 'time', col='site')  # -> None") == 'None'
