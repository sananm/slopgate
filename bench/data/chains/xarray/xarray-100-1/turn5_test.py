import importlib

_mod = importlib.import_module('xarray.namedarray.time_units')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'import warnings\nfrom xarray.coding.times import _unpack_netcdf_time_units\nfrom xarray.coding.variables import _is_time_like\nfrom xarray.namedarray.chunked_durations import split_time_units\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run("classify_time_units(['days since 2000-01-01', 'seconds', 'days accumulated', None])  # ['datetime', 'timedelta', 'other', 'other']") == "['datetime', 'timedelta', 'other', 'other']"

def test_call_1():
    assert _run("classify_time_units(['furlongs since 2000-01-01', 'Days', 'hours since', 'x since abc'])  # ['datetime', 'other', 'other', 'other']") == "['datetime', 'other', 'other', 'other']"

def test_call_2():
    assert _run("classify_time_units([' seconds', 'milliseconds', 'days since 1-1-1'])  # ['other', 'timedelta', 'datetime']") == "['other', 'timedelta', 'datetime']"

def test_call_3():
    assert _run('classify_time_units([])  # []') == '[]'

def test_call_4():
    assert _run("reference_groups(['days since 2000-01-01', 'hours since 2000-01-01', 'seconds since 1-1-1', 'seconds'])  # {'2000-01-01': ['days', 'hours'], '0001-1-1': ['seconds']}") == "{'2000-01-01': ['days', 'hours'], '0001-1-1': ['seconds']}"

def test_call_5():
    assert _run("reference_groups(['  days   since   1970-01-01  ', 'minutes since 1970-01-01', 'days since 1970-01-01'])  # {'1970-01-01': ['days', 'minutes', 'days']}") == "{'1970-01-01': ['days', 'minutes', 'days']}"

def test_call_6():
    assert _run("reference_groups(['days accumulated', 'x since abc', 'hours since'])  # {}") == '{}'

def test_call_7():
    assert _run("reference_groups(['days since 12-3-4 00:00'])  # {'0012-3-4 00:00': ['days']}") == "{'0012-3-4 00:00': ['days']}"

def test_call_8():
    assert _run("padded_references(['days since 1-1-1', 'hours since 2000-01-01'])  # [('days', '0001-1-1', True), ('hours', '2000-01-01', False)]") == "[('days', '0001-1-1', True), ('hours', '2000-01-01', False)]"

def test_call_9():
    assert _run("padded_references(['days since 01-01-2000'])  # [('days', '01-01-2000', False)]") == "[('days', '01-01-2000', False)]"

def test_call_10():
    assert _run("padded_references(['seconds', 'days accumulated', 'x since abc'])  # []") == '[]'

def test_call_11():
    assert _run("padded_references(['days since 10-02-03T00:00', 'hours since 0-1-1'])  # [('days', '0010-02-03T00:00', True), ('hours', '0000-1-1', True)]") == "[('days', '0010-02-03T00:00', True), ('hours', '0000-1-1', True)]"
