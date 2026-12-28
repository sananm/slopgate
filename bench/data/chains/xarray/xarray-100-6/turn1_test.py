import importlib

_mod = importlib.import_module('xarray.plot.axis_labels')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'from collections.abc import Hashable, Iterable\nimport numpy as np\nimport xarray as xr\nfrom xarray.plot.dataarray_plot import _add_labels\nfrom xarray.plot.utils import get_axis, label_from_attrs\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run('coord_labels(xr.DataArray([[1.0]], dims=("lat", "lon"), name="sst", attrs={"long_name": "Sea surface temperature anomaly", "units": "K"})) == [(\'lat\', \'lat\'), (\'lon\', \'lon\'), (\'sst\', \'Sea surface temperature\\nanomaly [K]\')]') == 'True'

def test_call_1():
    assert _run('coord_labels(xr.DataArray([1, 2], dims="t", coords={"t": ("t", [0, 1], {"standard_name": "time_offset", "unit": "s"})})) == [(\'t\', \'time_offset [s]\'), (None, \'\')]') == 'True'

def test_call_2():
    assert _run('coord_labels(xr.DataArray([0], dims="z", name="v", attrs={"standard_name": "height", "long_name": "Altitude", "units": "m", "unit": "km"})) == [(\'z\', \'z\'), (\'v\', \'Altitude [m]\')]') == 'True'

def test_call_3():
    assert _run('coord_labels(xr.DataArray([0], dims="x", name="r", attrs={"long_name": "$x_{1}$ $y_{2}$ long ratio name here", "units": "m"})) == [(\'x\', \'x\'), (\'r\', \'$x_{1}$ $y_{2}$ long ratio name here [m]\')]') == 'True'

def test_call_4():
    assert _run('coord_labels(xr.DataArray([0], dims="x", name="p", attrs={"long_name": "$5 per unit of very long output quantity", "units": "USD"}), skip=["x"]) == [(\'p\', \'$5 per unit of very long\\noutput quantity [USD]\')]') == 'True'

def test_call_5():
    assert _run('coord_labels(xr.DataArray([0], dims="x", name="u", attrs={"units": "m/s"}), extra=" (mean)") == [(\'x\', \'x\'), (\'u\', \'u (mean) [m/s]\')]') == 'True'

def test_call_6():
    assert _run('figure_size(size=3) == (4.0, 3.0)') == 'True'

def test_call_7():
    assert _run('figure_size(size=2, aspect="equal") == (2.0, 2.0)') == 'True'

def test_call_8():
    assert _run('figure_size(size=2, aspect=1.5) == (3.0, 2.0)') == 'True'

def test_call_9():
    assert _run('figure_size(figsize=(5, 4)) == (5.0, 4.0)') == 'True'

def test_call_10():
    assert _run('figure_size() is None') == 'True'

def test_call_11():
    assert _run('label_axes(xr.DataArray([1.0, 2.0], dims="time", coords={"time": np.array(["2000-01-01", "2000-01-02"], dtype="datetime64[ns]")}, name="T", attrs={"units": "K"}), "time") == (\'time\', \'T [K]\', \'ConciseDateFormatter\', \'ScalarFormatter\')') == 'True'

def test_call_12():
    assert _run('label_axes(xr.DataArray([[0.0]], dims=("y", "x"), coords={"y": ("y", [1.0], {"long_name": "Northing", "units": "km"})}), "x", "y") == (\'x\', \'Northing [km]\', \'ScalarFormatter\', \'ScalarFormatter\')') == 'True'
