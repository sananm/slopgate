import importlib

_mod = importlib.import_module('xarray.coding.timedelta_inspection')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'import numpy as np\nfrom xarray.coding.timedelta_resolution import decode_timedelta_counts\nfrom xarray.namedarray.pycompat import to_numpy\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run("nested_timedelta_counts([[1, 2], [3, 4]], 'minutes', 's')  # ('timedelta64[s]', [[60, 120], [180, 240]])") == "('timedelta64[s]', [[60, 120], [180, 240]])"

def test_call_1():
    assert _run("nested_timedelta_counts([0.5, 0.25], 'seconds', 's')  # ('timedelta64[ms]', [500, 250])") == "('timedelta64[ms]', [500, 250])"

def test_call_2():
    assert _run("nested_timedelta_counts(2, 'days', 's')  # ('timedelta64[s]', 172800)") == "('timedelta64[s]', 172800)"

def test_call_3():
    assert _run("nested_timedelta_counts([], 'hours')  # ('timedelta64[s]', [])") == "('timedelta64[s]', [])"

def test_call_4():
    assert _run("nested_timedelta_counts([float('nan'), float('nan')], 'days', 's')  # ('timedelta64[s]', [None, None])") == "('timedelta64[s]', [None, None])"

def test_call_5():
    assert _run("nested_timedelta_counts(__import__('xarray').DataArray([[0.5], [0.25]]), 'seconds', 's')  # ('timedelta64[ms]', [[500], [250]])") == "('timedelta64[ms]', [[500], [250]])"

def test_call_6():
    assert _run("durations_in_seconds([1, 2], 'hours')  # [3600.0, 7200.0]") == '[3600.0, 7200.0]'

def test_call_7():
    assert _run("durations_in_seconds([1.0, float('nan')], 'hours')  # [3600.0, None]") == '[3600.0, None]'

def test_call_8():
    assert _run("durations_in_seconds([1.5], 'Second', 's')  # [1.5]") == '[1.5]'

def test_call_9():
    assert _run("durations_in_seconds(__import__('pandas').Series([90, 30]), 'minutes', 's')  # [5400.0, 1800.0]") == '[5400.0, 1800.0]'

def test_call_10():
    assert _run("(lambda a: (durations_in_seconds(a, 'seconds', 's'), a.tolist()))(__import__('numpy').array([1.5, 2.0]))  # ([1.5, 2.0], [1.5, 2.0])") == '([1.5, 2.0], [1.5, 2.0])'

def test_call_11():
    assert _run("aligned_duration_mismatches([1, 2], 'seconds', [1000, 2500], 'milliseconds')  # [1]") == '[1]'

def test_call_12():
    assert _run("aligned_duration_mismatches([0.5, 0.25], 'seconds', [500, 251], 'milliseconds')  # [1]") == '[1]'

def test_call_13():
    assert _run("aligned_duration_mismatches([1.0, float('nan'), float('nan')], 'minutes', [60, 60, float('nan')], 'seconds')  # [1]") == '[1]'
