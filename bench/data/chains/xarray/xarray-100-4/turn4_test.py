import importlib

_mod = importlib.import_module('xarray.backends.netcdf4_readback_preview')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'import threading\nimport types\nimport numpy as np\nimport xarray as xr\nfrom xarray.backends.netCDF4_ import NetCDF4ArrayWrapper, NetCDF4DataStore\nfrom xarray.backends.netcdf4_hint_check import vlen_coercions\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run("raw_slice(xr.Dataset({'b': ('x', np.array([b'ab', b'c']))}), 'b', (1,))  # -> [b'c', b'']") == "[b'c', b'']"

def test_call_1():
    assert _run("raw_slice(xr.Dataset({'b': ('x', np.array([b'ab', b'c']))}), 'b', (slice(None), 0))  # -> [b'a', b'c']") == "[b'a', b'c']"

def test_call_2():
    assert _run("raw_slice(xr.Dataset({'u': ('x', np.array(['é']), {}, {'dtype': 'S1'})}), 'u', (0,))  # -> [b'\\xc3', b'\\xa9']") == "[b'\\xc3', b'\\xa9']"

def test_call_3():
    assert _run("raw_slice(xr.Dataset({'u': ('x', np.array(['hi', 'a']))}), 'u', (0,))  # -> 'hi'") == "'hi'"

def test_call_4():
    assert _run("unreadable_keys(xr.Dataset({'b': ('x', np.array([b'ab', b'c'])), 'n': ('x', np.array([1, 2]))}), (0, 1))  # -> ['n']") == "['n']"

def test_call_5():
    assert _run("unreadable_keys(xr.Dataset({'b': ('x', np.array([b'ab', b'c'])), 'n': ('x', np.array([1, 2]))}), (2,))  # -> ['b', 'n']") == "['b', 'n']"

def test_call_6():
    assert _run("unreadable_keys(xr.Dataset({'b': ('x', np.array([b'ab', b'c']))}), (0, 2))  # -> ['b']") == "['b']"

def test_call_7():
    assert _run("unreadable_keys(xr.Dataset({'n': ('x', np.array([1, 2]))}), (1,))  # -> []") == '[]'

def test_call_8():
    assert _run("coerced_heads(xr.Dataset({'s': ((), np.int32(5), {}, {'dtype': str})}))  # -> {'s': 5}") == "{'s': 5}"

def test_call_9():
    assert _run("coerced_heads(xr.Dataset({'e': ('x', np.array([], dtype='i4'), {}, {'dtype': str})}))  # -> {'e': None}") == "{'e': None}"

def test_call_10():
    assert _run("coerced_heads(xr.Dataset({'n': ('x', np.array([1]), {}, {'dtype': 'S1'})}))  # -> {}") == '{}'
