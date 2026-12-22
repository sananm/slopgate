import importlib

_mod = importlib.import_module('xarray.plot.facet_labels')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'from collections.abc import Hashable\nimport numpy as np\nimport xarray as xr\nfrom xarray.plot.axis_labels import label_axes\nfrom xarray.plot.dataarray_plot import line\nfrom xarray.plot.facetgrid import FacetGrid\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run("facet_line_labels(xr.DataArray(np.arange(6.0).reshape(2, 3), dims=('site', 't'), coords={'site': ['a', 'b'], 't': [0, 1, 2]}, name='temp', attrs={'units': 'K'}), x='t', col='site')  # -> [('site = a', 't', 'temp [K]'), ('site = b', 't', '')]") == "[('site = a', 't', 'temp [K]'), ('site = b', 't', '')]"

def test_call_1():
    assert _run("facet_line_labels(xr.DataArray(np.arange(6.0).reshape(2, 3), dims=('site', 't'), coords={'site': ['a', 'b'], 't': [0, 1, 2]}, name='temp', attrs={'units': 'K'}), x='t', row='site')  # -> [('site = a', '', 'temp [K]'), ('site = b', 't', 'temp [K]')]") == "[('site = a', '', 'temp [K]'), ('site = b', 't', 'temp [K]')]"

def test_call_2():
    assert _run("facet_line_labels(xr.DataArray(np.zeros((2, 2, 3)), dims=('r', 'c', 't'), coords={'r': [1, 2], 'c': [0.5, 0.25], 't': [0, 1, 2]}, name='v'), x='t', col='c', row='r')  # -> [('c = 0.5', '', 'v'), ('c = 0.25', '', ''), ('', 't', 'v'), ('', 't', '')]") == "[('c = 0.5', '', 'v'), ('c = 0.25', '', ''), ('', 't', 'v'), ('', 't', '')]"

def test_call_3():
    assert _run("facet_line_labels(xr.DataArray(np.zeros((4, 2)), dims=('k', 't'), coords={'k': [1, 2, 3, 4], 't': [0, 1]}, name='v'), x='t', col='k', col_wrap=2)  # -> [('k = 1', '', 'v'), ('k = 2', '', ''), ('k = 3', 't', 'v'), ('k = 4', 't', '')]") == "[('k = 1', '', 'v'), ('k = 2', '', ''), ('k = 3', 't', 'v'), ('k = 4', 't', '')]"

def test_call_4():
    assert _run("facet_line_labels(xr.DataArray(np.zeros((2, 3, 2)), dims=('site', 't', 'depth'), coords={'site': ['a', 'b'], 't': [0, 1, 2], 'depth': [5, 10]}), x='t', col='site', hue='depth')  # -> [('site = a', 't', ''), ('site = b', 't', '')]") == "[('site = a', 't', ''), ('site = b', 't', '')]"

def test_call_5():
    assert _run("facet_legend(xr.DataArray(np.zeros((2, 3, 2)), dims=('site', 't', 'depth'), coords={'site': ['a', 'b'], 't': [0, 1, 2], 'depth': ('depth', [5, 10], {'standard_name': 'depth', 'units': 'm'})}), x='t', hue='depth', col='site')  # -> ('depth [m]', ['5', '10'])") == "('depth [m]', ['5', '10'])"

def test_call_6():
    assert _run("facet_legend(xr.DataArray(np.zeros((2, 3, 2)), dims=('site', 't', 'depth'), coords={'site': ['a', 'b'], 't': [0, 1, 2], 'depth': ('depth', [5, 10], {'standard_name': 'depth', 'units': 'm'})}), x='t', col='site')  # -> ('depth [m]', ['5', '10'])") == "('depth [m]', ['5', '10'])"

def test_call_7():
    assert _run("facet_legend(xr.DataArray(np.arange(6.0).reshape(2, 3), dims=('site', 't'), coords={'site': ['a', 'b'], 't': [0, 1, 2]}, name='temp'), x='t', col='site')  # -> None") == 'None'

def test_call_8():
    assert _run("facet_legend(xr.DataArray(np.zeros((1, 2, 2)), dims=('site', 't', 'z'), coords={'site': [1], 't': [0, 1], 'z': ('z', [0.5, 1.5], {'long_name': 'depth below the sea surface level', 'units': 'm'})}), x='t', hue='z', col='site')  # -> ('depth below the sea surface\\nlevel [m]', ['0.5', '1.5'])") == "('depth below the sea surface\\nlevel [m]', ['0.5', '1.5'])"

def test_call_9():
    assert _run("panel_titles(xr.DataArray(np.ones((2, 3)), dims=('stn', 't'), coords={'stn': ('stn', [10, 20], {'units': 'km'}), 't': [0, 1, 2]}, name='p'), x='t', col='stn')  # -> [('stn = 10', 'stn = 10 [km]', 't', 'ScalarFormatter'), ('stn = 20', 'stn = 20 [km]', 't', 'ScalarFormatter')]") == "[('stn = 10', 'stn = 10 [km]', 't', 'ScalarFormatter'), ('stn = 20', 'stn = 20 [km]', 't', 'ScalarFormatter')]"

def test_call_10():
    assert _run("panel_titles(xr.DataArray(np.ones((1, 3)), dims=('site', 'time'), coords={'site': [7], 'time': np.array(['2020-01-01', '2020-01-02', '2020-01-03'], dtype='datetime64[ns]')}), x='time', col='site')  # -> [('site = 7', 'site = 7', 'time', 'ConciseDateFormatter')]") == "[('site = 7', 'site = 7', 'time', 'ConciseDateFormatter')]"

def test_call_11():
    assert _run("panel_titles(xr.DataArray(np.ones((1, 2)), dims=('measurement_station_id', 't'), coords={'measurement_station_id': [123456789], 't': ('t', [0, 1], {'long_name': 'time since the start of the experiment', 'units': 's'})}), x='t', col='measurement_station_id')  # -> [('measurement_station_id = 12...', 'measurement_station_id = 123456789', 'time since the start of the\\nexperiment [s]', 'ScalarFormatter')]") == "[('measurement_station_id = 12...', 'measurement_station_id = 123456789', 'time since the start of the\\nexperiment [s]', 'ScalarFormatter')]"
