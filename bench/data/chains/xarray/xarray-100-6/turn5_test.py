import importlib

_mod = importlib.import_module('xarray.plot.axis_roles')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'from collections.abc import Hashable, Iterable\nimport numpy as np\nimport xarray as xr\nfrom xarray.plot.dataarray_plot import _prepare_plot1d_data\nfrom xarray.plot.legend_inference import line_roles\nfrom xarray.plot.utils import _assert_valid_xy, _infer_xy_labels\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run('grid_axes(xr.DataArray(np.arange(6.0).reshape(3, 2), dims=("t", "s"), coords={"t": [0, 1, 2], "s": [10, 20], "lab": ("t", ["a", "b", "c"])}, name="v")) == (\'s\', \'t\', (\'t\', \'s\'))') == 'True'

def test_call_1():
    assert _run('grid_axes(xr.DataArray(np.arange(6.0).reshape(3, 2), dims=("t", "s"), coords={"t": [0, 1, 2], "s": [10, 20], "lab": ("t", ["a", "b", "c"])}, name="v"), x="t") == (\'t\', \'s\', (\'s\', \'t\'))') == 'True'

def test_call_2():
    assert _run('grid_axes(xr.DataArray(np.arange(6.0).reshape(3, 2), dims=("t", "s"), coords={"t": [0, 1, 2], "s": [10, 20], "lab": ("t", ["a", "b", "c"])}, name="v"), y="s") == (\'t\', \'s\', (\'s\', \'t\'))') == 'True'

def test_call_3():
    assert _run('grid_axes(xr.DataArray(np.arange(6.0).reshape(3, 2), dims=("t", "s"), coords={"t": [0, 1, 2], "s": [10, 20], "lab": ("t", ["a", "b", "c"])}, name="v"), x="s", y="t") == (\'s\', \'t\', (\'t\', \'s\'))') == 'True'

def test_call_4():
    assert _run('invalid_coords(xr.DataArray(np.arange(6.0).reshape(3, 2), dims=("t", "s"), coords={"t": [0, 1, 2], "s": [10, 20], "lab": ("t", ["a", "b", "c"])}, name="v"), ["t", "q", None, "q", "lab"]) == [(\'q\', "x must be one of None, \'lab\', \'s\', \'t\'. Received \'q\' instead.")]') == 'True'

def test_call_5():
    assert _run('invalid_coords(xr.DataArray(np.arange(6.0).reshape(3, 2), dims=("t", "s"), coords={"t": [0, 1, 2], "s": [10, 20], "lab": ("t", ["a", "b", "c"])}, name="v"), ["zz"], role="hue") == [(\'zz\', "hue must be one of None, \'lab\', \'s\', \'t\'. Received \'zz\' instead.")]') == 'True'

def test_call_6():
    assert _run('invalid_coords(xr.DataArray(np.arange(6.0).reshape(3, 2), dims=("t", "s"), coords={"t": [0, 1, 2], "s": [10, 20], "lab": ("t", ["a", "b", "c"])}, name="v").stack(z=("t", "s")), ["z", "t"]) == [(\'z\', "x must be one of None, \'lab\', \'s\', \'t\'. Received \'z\' instead.")]') == 'True'

def test_call_7():
    assert _run('invalid_coords(xr.DataArray(np.arange(6.0).reshape(3, 2), dims=("t", "s"), coords={"t": [0, 1, 2], "s": [10, 20], "lab": ("t", ["a", "b", "c"])}, name="v"), ["s", "t", None]) == []') == 'True'

def test_call_8():
    assert _run('point_layout(xr.DataArray(np.arange(6.0).reshape(3, 2), dims=("t", "s"), coords={"t": [0, 1, 2], "s": [10, 20], "lab": ("t", ["a", "b", "c"])}, name="v"), "t") == [(\'y\', \'v\', 6), (\'x\', \'t\', 6), (\'hue\', \'s\', 6)]') == 'True'

def test_call_9():
    assert _run('point_layout(xr.DataArray(np.arange(6.0).reshape(3, 2), dims=("t", "s"), coords={"t": [0, 1, 2], "s": [10, 20], "lab": ("t", ["a", "b", "c"])}, name="v"), "t", lines=True) == [(\'y\', \'v\', 8), (\'x\', \'t\', 8), (\'hue\', \'s\', 8)]') == 'True'

def test_call_10():
    assert _run('point_layout(xr.DataArray(np.arange(6.0).reshape(3, 2), dims=("t", "s"), coords={"t": [0, 1, 2], "s": [10, 20], "lab": ("t", ["a", "b", "c"])}, name="v"), "s", lines=True) == [(\'y\', \'v\', 9), (\'x\', \'s\', 9), (\'hue\', \'t\', 9)]') == 'True'

def test_call_11():
    assert _run('point_layout(xr.DataArray(np.arange(6).reshape(3, 2), dims=("t", "s"), coords={"t": [0, 1, 2], "s": [10, 20]}, name="v"), "t", lines=True) == [(\'y\', \'v\', 6), (\'x\', \'t\', 6), (\'hue\', \'s\', 6)]') == 'True'

def test_call_12():
    assert _run('point_layout(xr.DataArray(np.arange(6.0).reshape(3, 2), dims=("t", "s"), coords={"t": [0, 1, 2], "s": [10, 20], "lab": ("t", ["a", "b", "c"])}, name="v"), "s", hue="t") == [(\'y\', \'v\', 6), (\'x\', \'s\', 6), (\'hue\', \'t\', 6)]') == 'True'

def test_call_13():
    assert _run('point_layout(xr.DataArray(np.arange(3.0), dims=("t",), coords={"t": [0, 1, 2]}, name="v"), "t", lines=True) == [(\'y\', \'v\', 3), (\'x\', \'t\', 3)]') == 'True'
