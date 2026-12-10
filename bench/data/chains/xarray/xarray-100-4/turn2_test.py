import importlib

_mod = importlib.import_module('xarray.backends.netcdf4_string_audit')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'import numpy as np\nimport xarray as xr\nfrom xarray.backends.netCDF4_ import _encode_nc4_variable, _nc4_dtype\nfrom xarray.backends.netcdf4_write_plan import planned_layout\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run('string_storage(xr.Dataset({"u": ("x", ["ab", "c"]), "b": ("x", [b"ab", b"c"]), "f": ("x", [1.0, 2.0])}))  # {\'u\': \'vlen\', \'b\': \'char\'}') == "{'u': 'vlen', 'b': 'char'}"

def test_call_1():
    assert _run('string_storage(xr.Dataset({"u": xr.Variable("x", ["ab"], encoding={"dtype": "S1"}), "b": xr.Variable("x", [b"ab"], encoding={"dtype": str})}))  # {\'u\': \'char\', \'b\': \'vlen\'}') == "{'u': 'char', 'b': 'vlen'}"

def test_call_2():
    assert _run('consumed_encoding(xr.Dataset({"u": xr.Variable("x", ["ab"], encoding={"dtype": "S1", "_Encoding": "latin-1", "char_dim_name": "nchar"})}))  # {\'u\': [\'_Encoding\', \'char_dim_name\', \'dtype\']}') == "{'u': ['_Encoding', 'char_dim_name', 'dtype']}"

def test_call_3():
    assert _run('consumed_encoding(xr.Dataset({"u": xr.Variable("x", ["ab"], encoding={"char_dim_name": "n", "_Encoding": "utf-8"}), "f": xr.Variable("x", [1.0], encoding={"zlib": True})}))  # {}') == '{}'

def test_call_4():
    assert _run('consumed_encoding(xr.Dataset({"b": xr.Variable("x", [b"ab"], encoding={"char_dim_name": "n"}), "s": xr.Variable("x", ["q"], encoding={"dtype": str})}))  # {\'b\': [\'char_dim_name\'], \'s\': [\'dtype\']}') == "{'b': ['char_dim_name'], 's': ['dtype']}"

def test_call_5():
    assert _run('consumed_encoding(xr.Dataset({"f": ("x", [1.0, 2.0])}))  # {}') == '{}'

def test_call_6():
    assert _run('classic_changes(xr.Dataset({"a": ("x", np.array([1, 2], dtype="int64")), "b": ("x", [0.5, 1.5])}))  # [(\'a\', \'i8\', \'i4\', ())]') == "[('a', 'i8', 'i4', ())]"

def test_call_7():
    assert _run('classic_changes(xr.Dataset({"s": ("x", ["ab", "cde"]), "c": ("x", [b"ab", b"c"])}))  # [(\'s\', \'str\', \'S1\', (\'string3\',))]') == "[('s', 'str', 'S1', ('string3',))]"

def test_call_8():
    assert _run('classic_changes(xr.Dataset({"f": ("x", np.array([1, 2], dtype="float32"))}))  # []') == '[]'

def test_call_9():
    assert _run('classic_changes(xr.Dataset({"e": ("x", np.array([1, 2], dtype=">i8"))}))  # [(\'e\', \'i8\', \'i4\', ())]') == "[('e', 'i8', 'i4', ())]"

def test_call_10():
    assert _run('string_storage(xr.Dataset())  # {}') == '{}'
