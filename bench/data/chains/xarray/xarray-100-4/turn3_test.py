import importlib

_mod = importlib.import_module('xarray.backends.netcdf4_hint_check')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'import numpy as np\nimport xarray as xr\nfrom xarray.backends.netCDF4_ import _check_encoding_dtype_is_vlen_string, _encode_nc4_variable, _nc4_dtype\nfrom xarray.backends.netcdf4_string_audit import consumed_encoding\nfrom xarray.coding.strings import is_unicode_dtype\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run('rejected_dtype_hints(xr.Dataset({\'a\': xr.Variable(\'x\', [\'ab\', \'c\'], encoding={\'dtype\': \'i4\'})})) == [(\'a\', "\'i4\'")]') == 'True'

def test_call_1():
    assert _run("rejected_dtype_hints(xr.Dataset({'a': xr.Variable('x', ['ab', 'c'], encoding={'dtype': 'S1'})})) == []") == 'True'

def test_call_2():
    assert _run('rejected_dtype_hints(xr.Dataset({\'a\': xr.Variable(\'x\', [\'ab\', \'c\'], encoding={\'dtype\': bytes})})) == [(\'a\', "<class \'bytes\'>")]') == 'True'

def test_call_3():
    assert _run("rejected_dtype_hints(xr.Dataset({'a': xr.Variable('x', ['ab', 'c'], encoding={'dtype': str})})) == []") == 'True'

def test_call_4():
    assert _run('rejected_dtype_hints(xr.Dataset({\'f\': xr.Variable(\'x\', [1.0, 2.0], encoding={\'dtype\': np.dtype(\'float32\')})})) == [(\'f\', "dtype(\'float32\')")]') == 'True'

def test_call_5():
    assert _run("vlen_coercions(xr.Dataset({'n': xr.Variable('x', np.array([1, 2], dtype='int64'), encoding={'dtype': str})})) == [('n', 'i8')]") == 'True'

def test_call_6():
    assert _run("vlen_coercions(xr.Dataset({'b': xr.Variable('x', np.array([b'ab', b'c']), encoding={'dtype': str})})) == [('b', 'S2')]") == 'True'

def test_call_7():
    assert _run("vlen_coercions(xr.Dataset({'s': xr.Variable('x', ['ab', 'c'], encoding={'dtype': str})})) == []") == 'True'

def test_call_8():
    assert _run("vlen_coercions(xr.Dataset({'b': xr.Variable('x', np.array([b'ab', b'c']))})) == []") == 'True'

def test_call_9():
    assert _run("consumable_hints(xr.Dataset({'s': xr.Variable('x', ['ab', 'c'], encoding={'dtype': 'S1', 'char_dim_name': 'nchar', '_Encoding': 'utf-8'})})) == {'s': ['_Encoding', 'char_dim_name', 'dtype']}") == 'True'

def test_call_10():
    assert _run("consumable_hints(xr.Dataset({'a': xr.Variable('x', ['ab', 'c'], encoding={'dtype': 'i4'}), 's': xr.Variable('x', ['ab', 'c'], encoding={'dtype': str})})) == {'s': ['dtype']}") == 'True'

def test_call_11():
    assert _run("consumable_hints(xr.Dataset({'s': xr.Variable('x', ['ab', 'c'], encoding={'char_dim_name': 'nchar'})})) == {}") == 'True'

def test_call_12():
    assert _run("consumable_hints(xr.Dataset({'b': xr.Variable('x', np.array([b'ab', b'c']), encoding={'char_dim_name': 'nchar'})})) == {'b': ['char_dim_name']}") == 'True'
