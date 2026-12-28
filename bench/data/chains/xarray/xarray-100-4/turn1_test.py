import importlib

_mod = importlib.import_module('xarray.backends.netcdf4_write_plan')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'import types\nimport numpy as np\nimport xarray as xr\nfrom xarray.backends.netCDF4_ import NetCDF4DataStore, _get_datatype\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run('planned_layout(xr.Dataset({"a": ("x", np.array([1, 2], dtype="int64"))}), "NETCDF4")  # [(\'a\', (\'x\',), \'i8\')]') == "[('a', ('x',), 'i8')]"

def test_call_1():
    assert _run('planned_layout(xr.Dataset({"a": ("x", np.array([1, 2], dtype="int64"))}), "NETCDF4_CLASSIC")  # [(\'a\', (\'x\',), \'i4\')]') == "[('a', ('x',), 'i4')]"

def test_call_2():
    assert _run('planned_layout(xr.Dataset({"s": ("x", ["ab", "xyz"])}), "NETCDF4")  # [(\'s\', (\'x\',), \'str\')]') == "[('s', ('x',), 'str')]"

def test_call_3():
    assert _run('planned_layout(xr.Dataset({"s": ("x", ["ab", "xyz"])}), "NETCDF4_CLASSIC")  # [(\'s\', (\'x\', \'string3\'), \'S1\')]') == "[('s', ('x', 'string3'), 'S1')]"

def test_call_4():
    assert _run('planned_layout(xr.Dataset({"b": ("x", np.array([b"ab", b"xyz"]))}))  # [(\'b\', (\'x\', \'string3\'), \'S1\')]') == "[('b', ('x', 'string3'), 'S1')]"

def test_call_5():
    assert _run('planned_layout(xr.Dataset({"f": ("x", np.array([1.0], dtype=">f8")), "m": ("x", [True])}), "NETCDF3_64BIT")  # [(\'f\', (\'x\',), \'f8\'), (\'m\', (\'x\',), \'i1\')]') == "[('f', ('x',), 'f8'), ('m', ('x',), 'i1')]"

def test_call_6():
    assert _run('char_dimensions(xr.Dataset({"p": ("x", np.array([b"abc"])), "q": ("y", np.array([b"hello"]))}))  # {\'string3\': 3, \'string5\': 5}') == "{'string3': 3, 'string5': 5}"

def test_call_7():
    assert _run('char_dimensions(xr.Dataset({"s": ("x", ["ab", "xyz"])}))  # {}') == '{}'

def test_call_8():
    assert _run('char_dimensions(xr.Dataset({"s": xr.Variable("x", ["é"], encoding={"char_dim_name": "nchar"})}), "NETCDF4_CLASSIC")  # {\'nchar\': 2}') == "{'nchar': 2}"

def test_call_9():
    assert _run('unwritable_variables(xr.Dataset({"m": ("x", [True]), "a": ("x", [1])}), "NETCDF4")  # [(\'m\', \'ValueError\')]') == "[('m', 'ValueError')]"

def test_call_10():
    assert _run('unwritable_variables(xr.Dataset({"a": ("x", np.array([2**40]))}), "NETCDF4_CLASSIC")  # [(\'a\', \'ValueError\')]') == "[('a', 'ValueError')]"

def test_call_11():
    assert _run('unwritable_variables(xr.Dataset({"t": xr.Variable("x", [1.0], encoding={"endian": "big"}), "u": xr.Variable("x", np.array([1.0], dtype=">f8"), encoding={"endian": "big"})}))  # [(\'t\', \'NotImplementedError\')]') == "[('t', 'NotImplementedError')]"

def test_call_12():
    assert _run('unwritable_variables(xr.Dataset({"s": xr.Variable("x", ["ab"], encoding={"dtype": str})}), "NETCDF4_CLASSIC")  # [(\'s\', \'ValueError\')]') == "[('s', 'ValueError')]"

def test_call_13():
    assert _run('unwritable_variables(xr.Dataset({"s": xr.Variable("x", ["ab"], encoding={"dtype": str})}), "NETCDF4")  # []') == '[]'
