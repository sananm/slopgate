import importlib

_mod = importlib.import_module('xarray.coding.duration_screening')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'import warnings\nimport numpy as np\nfrom pandas.errors import OutOfBoundsTimedelta\nfrom xarray.coding.timedelta_inspection import aligned_duration_mismatches\nfrom xarray.coding.times import _check_timedelta_range, _decode_to_timedelta, _netcdf_to_numpy_timeunit, _unpack_netcdf_time_units\nfrom xarray.namedarray.pycompat import to_numpy\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run("split_duration_units('hours since 2000-01-01') == ('h', '2000-01-01')") == 'True'

def test_call_1():
    assert _run("split_duration_units('Days since 1-1-1 00:00') == ('D', '0001-1-1 00:00')") == 'True'

def test_call_2():
    assert _run("split_duration_units('minutes since  1999-12-31 ') == ('m', '1999-12-31')") == 'True'

def test_call_3():
    assert _run("split_duration_units('millisecond') == ('ms', None)") == 'True'

def test_call_4():
    assert _run("duration_value_status([1, -9223372036854775808, 3], 'hours') == ['ok', 'nat', 'ok']") == 'True'

def test_call_5():
    assert _run("duration_value_status([1.0, float('nan'), 1e19], 'seconds') == ['ok', 'nat', 'overflow']") == 'True'

def test_call_6():
    assert _run("duration_value_status(np.array([10**5, 2 * 10**14]), 'days since 1970-01-01') == ['ok', 'overflow']") == 'True'

def test_call_7():
    assert _run("duration_value_status(np.array([5, 2**63], dtype=np.uint64), 'seconds') == ['ok', 'overflow']") == 'True'

def test_call_8():
    assert _run("duration_value_status([], 'hours') == []") == 'True'

def test_call_9():
    assert _run("overflow_tolerant_mismatches([1, 2, 3], 'hours', [60, 121, 180], 'minutes') == [1]") == 'True'

def test_call_10():
    assert _run("overflow_tolerant_mismatches([1.0, 1e19, float('nan')], 'seconds since 2000-01-01', [1000, 0, -9223372036854775808], 'milliseconds') == [1]") == 'True'

def test_call_11():
    assert _run("overflow_tolerant_mismatches([[1, 2], [3, 4]], 'days', [[24, 48], [72, 95]], 'hours') == [3]") == 'True'

def test_call_12():
    assert _run("overflow_tolerant_mismatches([5], 'seconds', [2 * 10**14], 'days') == [0]") == 'True'
