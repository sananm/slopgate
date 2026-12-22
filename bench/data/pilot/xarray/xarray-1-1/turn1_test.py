import importlib

_mod = importlib.import_module('xarray.coding.timedelta_resolution')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'import warnings\nimport numpy as np\nfrom xarray.coding.times import _NS_PER_TIME_DELTA, _check_higher_resolution, _netcdf_to_numpy_timeunit, _numbers_to_timedelta, decode_cf_timedelta\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run("fitting_resolution([1.5, 2.0], 'hours') == 's'") == 'True'

def test_call_1():
    assert _run("fitting_resolution([0.25], 'seconds') == 'ms'") == 'True'

def test_call_2():
    assert _run("fitting_resolution([1.5], 'milliseconds') == 'us'") == 'True'

def test_call_3():
    assert _run("fitting_resolution([1e-10], 'seconds') == 'ns'") == 'True'

def test_call_4():
    assert _run("fitting_resolution([3], 'Day') == 's'") == 'True'

def test_call_5():
    assert _run("fitting_resolution([0.5], 'nanoseconds') == 'ns'") == 'True'

def test_call_6():
    assert _run("decode_timedelta_counts([1.5, float('nan')], 'hours', time_unit='s') == ('timedelta64[s]', [5400, None])") == 'True'

def test_call_7():
    assert _run("decode_timedelta_counts([0.25], 'seconds', time_unit='s') == ('timedelta64[ms]', [250])") == 'True'

def test_call_8():
    assert _run("decode_timedelta_counts([3], 'milliseconds', time_unit='s') == ('timedelta64[ms]', [3])") == 'True'

def test_call_9():
    assert _run("decode_timedelta_counts([1, 2], 'days') == ('timedelta64[ns]', [86400000000000, 172800000000000])") == 'True'

def test_call_10():
    assert _run("decode_timedelta_counts([float('nan')], 'hours', time_unit='s') == ('timedelta64[s]', [None])") == 'True'

def test_call_11():
    assert _run("missing_timedelta_positions([1.0, float('nan'), 3.0, float('nan')], 'days') == [1, 3]") == 'True'

def test_call_12():
    assert _run("missing_timedelta_positions([5, -9223372036854775808], 'minutes') == [1]") == 'True'

def test_call_13():
    assert _run("missing_timedelta_positions([], 'hours') == []") == 'True'
