import importlib

_mod = importlib.import_module('xarray.plot.legend_layout')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'from collections.abc import Hashable\nimport numpy as np\nimport xarray as xr\nfrom xarray.plot.dataarray_plot import line\nfrom xarray.plot.facet_labels import facet_legend\nfrom xarray.plot.facetgrid import FacetGrid\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run("facet_figsize(xr.DataArray(np.zeros((4, 2, 3)), dims=('t', 'site', 'panel'), coords={'site': [10, 20], 'panel': ['a', 'b', 'c']}), col='panel')  # -> (1, 3, 10.0, 3.0, 0)") == '(1, 3, 10.0, 3.0, 0)'

def test_call_1():
    assert _run("facet_figsize(xr.DataArray(np.zeros((4, 2, 3)), dims=('t', 'site', 'panel'), coords={'site': [10, 20], 'panel': ['a', 'b', 'c']}), col='panel', col_wrap=2)  # -> (2, 2, 7.0, 6.0, 1)") == '(2, 2, 7.0, 6.0, 1)'

def test_call_2():
    assert _run("facet_figsize(xr.DataArray(np.zeros((4, 2, 3)), dims=('t', 'site', 'panel'), coords={'site': [10, 20], 'panel': ['a', 'b', 'c']}), row='panel')  # -> (3, 1, 4.0, 9.0, 0)") == '(3, 1, 4.0, 9.0, 0)'

def test_call_3():
    assert _run("facet_figsize(xr.DataArray(np.zeros((4, 2, 3)), dims=('t', 'site', 'panel'), coords={'site': [10, 20], 'panel': ['a', 'b', 'c']}), col='panel', row='site', size=2, aspect=1.5)  # -> (2, 3, 10.0, 4.0, 0)") == '(2, 3, 10.0, 4.0, 0)'

def test_call_4():
    assert _run("legend_margin(xr.DataArray(np.arange(24.0).reshape(4, 2, 3), dims=('t', 'site', 'panel'), coords={'site': [10, 20], 'panel': ['a', 'b', 'c']}), x='t', hue='site', col='panel')  # -> (10.0, 3.0, True, 0.02)") == '(10.0, 3.0, True, 0.02)'

def test_call_5():
    assert _run("legend_margin(xr.DataArray(np.arange(24.0).reshape(4, 2, 3), dims=('t', 'site', 'panel'), coords={'site': [10, 20], 'panel': ['a', 'b', 'c']}), x='t', hue='panel', row='site')  # -> (4.0, 6.0, True, 0.02)") == '(4.0, 6.0, True, 0.02)'

def test_call_6():
    assert _run("legend_margin(xr.DataArray(np.arange(24.0).reshape(4, 2, 3), dims=('t', 'site', 'panel'), coords={'site': [10, 20], 'panel': ['a', 'b', 'c']}).isel(site=0), x='t', col='panel')  # -> None") == 'None'

def test_call_7():
    assert _run("legend_text(xr.DataArray(np.arange(24.0).reshape(4, 2, 3), dims=('t', 'site', 'panel'), coords={'site': [10, 20], 'panel': ['a', 'b', 'c']}), x='t', hue='site', col='panel')  # -> ('site', ['10', '20'], True)") == "('site', ['10', '20'], True)"

def test_call_8():
    assert _run("legend_text(xr.DataArray(np.arange(24.0).reshape(4, 2, 3), dims=('t', 'site', 'panel'), coords={'site': ('site', [10, 20], {'units': 'km'}), 'panel': ['a', 'b', 'c']}), x='t', hue='site', col='panel')  # -> ('site [km]', ['10', '20'], True)") == "('site [km]', ['10', '20'], True)"

def test_call_9():
    assert _run("legend_text(xr.DataArray(np.arange(24.0).reshape(4, 2, 3), dims=('t', 'site', 'panel'), coords={'site': [10, 20], 'panel': ['a', 'b', 'c']}), x='t', hue='site', col='panel', label='Station')  # -> ('Station', ['10', '20'], False)") == "('Station', ['10', '20'], False)"

def test_call_10():
    assert _run("legend_text(xr.DataArray(np.arange(24.0).reshape(4, 2, 3), dims=('t', 'site', 'panel'), coords={'site': [10, 20], 'panel': ['a', 'b', 'c']}), x='t', hue='panel', col='site')  # -> ('panel', ['a', 'b', 'c'], True)") == "('panel', ['a', 'b', 'c'], True)"

def test_call_11():
    assert _run("legend_text(xr.DataArray(np.arange(24.0).reshape(4, 2, 3), dims=('t', 'site', 'panel'), coords={'site': [0.5, 1.5], 'panel': ['a', 'b', 'c']}), x='t', hue='site', col='panel')  # -> ('site', ['0.5', '1.5'], True)") == "('site', ['0.5', '1.5'], True)"

def test_call_12():
    assert _run("legend_text(xr.DataArray(np.arange(24.0).reshape(4, 2, 3), dims=('t', 'site', 'panel'), coords={'site': [10, 20], 'panel': ['a', 'b', 'c']}).isel(site=0), x='t', col='panel')  # -> None") == 'None'
