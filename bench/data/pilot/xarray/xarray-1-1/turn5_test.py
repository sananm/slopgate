import importlib

_mod = importlib.import_module('xarray.coding.duration_units')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'import numpy as np\nimport pandas as pd\nfrom xarray.coding.duration_scaling import rescaled_counts\nfrom xarray.coding.duration_screening import split_duration_units\nfrom xarray.coding.times import _infer_needed_units_numpy, _numpy_to_netcdf_timeunit, _unit_timedelta_numpy\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run("canonical_units('Hour')  # -> 'hours'") == "'hours'"

def test_call_1():
    assert _run("canonical_units('  MINUTES since 2000-01-01 ')  # -> 'minutes since 2000-01-01'") == "'minutes since 2000-01-01'"

def test_call_2():
    assert _run("canonical_units('day since 1-1-1')  # -> 'days since 0001-1-1'") == "'days since 0001-1-1'"

def test_call_3():
    assert _run("coarsest_whole_unit([48, 72], 'hours since 2000-01-01')  # -> 'days'") == "'days'"

def test_call_4():
    assert _run("coarsest_whole_unit([1.5, 3.0], 'hours')  # -> 'minutes'") == "'minutes'"

def test_call_5():
    assert _run("coarsest_whole_unit([0.25, float('nan')], 'days')  # -> 'hours'") == "'hours'"

def test_call_6():
    assert _run("coarsest_whole_unit([2.5], 'seconds')  # -> 'milliseconds'") == "'milliseconds'"

def test_call_7():
    assert _run("coarsest_whole_unit([], 'Second')  # -> 'seconds'") == "'seconds'"

def test_call_8():
    assert _run("coarsest_whole_unit([float('nan')], 'Minute')  # -> 'minutes'") == "'minutes'"

def test_call_9():
    assert _run("coarsest_whole_unit([-90], 'minutes')  # -> 'minutes'") == "'minutes'"

def test_call_10():
    assert _run("rebased_counts([0, 1, 2], 'days since 2000-01-01', '2000-01-02')  # -> ('days', [-1, 0, 1])") == "('days', [-1, 0, 1])"

def test_call_11():
    assert _run("rebased_counts([0, 1, float('nan')], 'days since 2000-01-01', '2000-01-01T06:00')  # -> ('hours', [-6, 18, None])") == "('hours', [-6, 18, None])"

def test_call_12():
    assert _run("rebased_counts([1.5], 'hours since 2000-01-01', '2000-01-01 00:30')  # -> ('minutes', [60])") == "('minutes', [60])"
