import importlib

_mod = importlib.import_module('xarray.coding.duration_scaling')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'import warnings\nimport numpy as np\nfrom xarray.coding.duration_screening import duration_value_status\nfrom xarray.coding.times import _unit_timedelta_numpy, _unpack_netcdf_time_units\nfrom xarray.namedarray.pycompat import to_numpy\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run("unit_step_seconds('hours since 2000-01-01')  # 3600.0") == '3600.0'

def test_call_1():
    assert _run("unit_step_seconds('Day')  # 86400.0") == '86400.0'

def test_call_2():
    assert _run("unit_step_seconds('milliseconds')  # 0.001") == '0.001'

def test_call_3():
    assert _run("unit_step_seconds('  minute ')  # 60.0") == '60.0'

def test_call_4():
    assert _run("screened_seconds([1.5, float('nan'), 1e20], 'hours')  # ([5400.0, None, None], [2])") == '([5400.0, None, None], [2])'

def test_call_5():
    assert _run("screened_seconds([[0, 2], [-3, -9223372036854775808]], 'minutes since 1990-1-1')  # ([0.0, 120.0, -180.0, None], [])") == '([0.0, 120.0, -180.0, None], [])'

def test_call_6():
    assert _run("screened_seconds([], 'days')  # ([], [])") == '([], [])'

def test_call_7():
    assert _run("screened_seconds([18446744073709551615], 'seconds')  # ([None], [0])") == '([None], [0])'

def test_call_8():
    assert _run("screened_seconds([250, 500], 'milliseconds')  # ([0.25, 0.5], [])") == '([0.25, 0.5], [])'

def test_call_9():
    assert _run("rescaled_counts([1, 2, -9223372036854775808], 'hours', 'minutes')  # [60, 120, None]") == '[60, 120, None]'

def test_call_10():
    assert _run("rescaled_counts([1.5, float('nan'), 0.25], 'days since 2001-01-01', 'hours')  # [36, None, 6]") == '[36, None, 6]'

def test_call_11():
    assert _run("rescaled_counts([3, 1e20], 'seconds', 'milliseconds')  # [3000, None]") == '[3000, None]'

def test_call_12():
    assert _run("rescaled_counts([], 'hours', 'seconds')  # []") == '[]'
