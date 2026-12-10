import importlib

_mod = importlib.import_module('xarray.backends.netcdf4_byteorder_preview')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'import types\nimport numpy as np\nimport xarray as xr\nfrom xarray.backends.h5netcdf_ import H5NetCDFStore\nfrom xarray.backends.netCDF4_ import NetCDF4DataStore, _force_native_endianness\nfrom xarray.backends.netcdf4_readback_preview import raw_slice\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run('byteorder_changes(xr.Dataset({"a": ("x", np.array([1, 2], dtype=">i4")), "b": ("x", np.array([1.5, 2.5]))}))  # {\'a\': (\'>i4\', \'<i4\')}') == "{'a': ('>i4', '<i4')}"

def test_call_1():
    assert _run('byteorder_changes(xr.Dataset({"a": ("x", np.array([1], dtype="<i2"))}))  # {}') == '{}'

def test_call_2():
    assert _run('byteorder_changes(xr.Dataset({"a": xr.Variable("x", np.array([1.0], dtype=">f8"), encoding={"endian": "big"})}))  # {\'a\': (\'>f8\', \'<f8\')}') == "{'a': ('>f8', '<f8')}"

def test_call_3():
    assert _run('byteorder_changes(xr.Dataset({"c": xr.Variable("x", [1], encoding={"endian": "big"})}))  # {}') == '{}'

def test_call_4():
    assert _run('endian_refusals(xr.Dataset({"c": xr.Variable("x", [1], encoding={"endian": "big"}), "d": xr.Variable("x", [2], encoding={"endian": "native"})}))  # [(\'c\', "\'big\'")]') == '[(\'c\', "\'big\'")]'

def test_call_5():
    assert _run('endian_refusals(xr.Dataset({"a": xr.Variable("x", np.array([1], dtype=">i4"), encoding={"endian": "big"})}))  # []') == '[]'

def test_call_6():
    assert _run('endian_refusals(xr.Dataset({"e": xr.Variable("x", np.array([1], dtype="<i4"), encoding={"endian": "little"})}))  # [(\'e\', "\'little\'")]') == '[(\'e\', "\'little\'")]'

def test_call_7():
    assert _run('engine_readback(xr.Dataset({"a": ("x", np.array([3, 4], dtype=">i4")), "s": ("x", np.array(["ab", "c"]))}), (1,))  # [(\'a\', \'>i4\', \'<i4\', 4)]') == "[('a', '>i4', '<i4', 4)]"

def test_call_8():
    assert _run('engine_readback(xr.Dataset({"a": ("x", np.array([3, 4], dtype=">i4"))}), (5,))  # [(\'a\', \'>i4\', \'<i4\', None)]') == "[('a', '>i4', '<i4', None)]"

def test_call_9():
    assert _run('engine_readback(xr.Dataset({"m": (("x", "y"), np.arange(4, dtype=">f4").reshape(2, 2))}), (slice(None), 0))  # [(\'m\', \'>f4\', \'<f4\', [0.0, 2.0])]') == "[('m', '>f4', '<f4', [0.0, 2.0])]"

def test_call_10():
    assert _run('engine_readback(xr.Dataset({"c": xr.Variable("x", [1], encoding={"endian": "big"})}), (0,))  # []') == '[]'

def test_call_11():
    assert _run('engine_readback(xr.Dataset({"z": ((), np.array(7, dtype=">i8"))}), ())  # [(\'z\', \'>i8\', \'<i8\', 7)]') == "[('z', '>i8', '<i8', 7)]"
