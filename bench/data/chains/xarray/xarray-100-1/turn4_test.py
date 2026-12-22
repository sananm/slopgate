import importlib

_mod = importlib.import_module('xarray.namedarray.chunked_durations')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'import re\nimport warnings\nimport numpy as np\nimport dask.array as da\nfrom xarray.coding.times import _ensure_padded_year, _lazily_encode_cf_timedelta, _numpy_dtype_to_netcdf_timeunit\nfrom xarray.namedarray.chunked_times import encode_time_chunks\nfrom xarray.namedarray.parallelcompat import get_chunked_array_type\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run("encode_duration_chunks([1, 2, 3], 'ns', 2)  # -> ('nanoseconds', 'int64', [1000000000, 2000000000, 3000000000])") == "('nanoseconds', 'int64', [1000000000, 2000000000, 3000000000])"

def test_call_1():
    assert _run("encode_duration_chunks([60, 120], 's', 1)  # -> ('seconds', 'int64', [60, 120])") == "('seconds', 'int64', [60, 120])"

def test_call_2():
    assert _run("encode_duration_chunks([86400], 'ms', 1)  # -> ('milliseconds', 'int64', [86400000])") == "('milliseconds', 'int64', [86400000])"

def test_call_3():
    assert _run("encode_duration_chunks([0, 5], 'us', 2)  # -> ('microseconds', 'int64', [0, 5000000])") == "('microseconds', 'int64', [0, 5000000])"

def test_call_4():
    assert _run("describe_time_encoding(['2000-01-01', '2000-01-02', '2000-01-03'], None, 3)  # -> ('days', '2000-01-01', [0, 1, 2], False)") == "('days', '2000-01-01', [0, 1, 2], False)"

def test_call_5():
    assert _run("describe_time_encoding(['2000-01-01', '2000-01-02', '2000-01-03'], 2, 3)  # -> ('nanoseconds', '1970-01-01', [946684800000000000, 946771200000000000, 946857600000000000], True)") == "('nanoseconds', '1970-01-01', [946684800000000000, 946771200000000000, 946857600000000000], True)"

def test_call_6():
    assert _run("describe_time_encoding(['1970-01-01', '1970-01-01T00:00:01'], 1, 1)  # -> ('nanoseconds', '1970-01-01', [0, 1000000000], False)") == "('nanoseconds', '1970-01-01', [0, 1000000000], False)"

def test_call_7():
    assert _run("describe_time_encoding(['2000-01-01', '2000-01-01T06:00'], None, 2)  # -> ('hours', '2000-01-01', [0, 6], False)") == "('hours', '2000-01-01', [0, 6], False)"

def test_call_8():
    assert _run("split_time_units(['days since 1-1-1'])  # -> [('days', '0001-1-1')]") == "[('days', '0001-1-1')]"

def test_call_9():
    assert _run("split_time_units(['hours since 2000-01-01', 'seconds since 10-2-3 1200'])  # -> [('hours', '2000-01-01'), ('seconds', '10-2-3 1200')]") == "[('hours', '2000-01-01'), ('seconds', '10-2-3 1200')]"

def test_call_10():
    assert _run("split_time_units(['minutes  since  99-12-31 00:00:0.0'])  # -> [('minutes', '0099-12-31 00:00:0.0')]") == "[('minutes', '0099-12-31 00:00:0.0')]"

def test_call_11():
    assert _run('split_time_units([])  # -> []') == '[]'
