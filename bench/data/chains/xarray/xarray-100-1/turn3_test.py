import importlib

_mod = importlib.import_module('xarray.namedarray.chunked_times')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'import numpy as np\nimport dask.array as da\nfrom xarray.coding.times import _eagerly_encode_cf_datetime, _lazily_encode_cf_datetime, encode_cf_datetime\nfrom xarray.namedarray.chunk_inspection import chunk_mismatch\nfrom xarray.namedarray.parallelcompat import get_chunked_array_type\nfrom xarray.namedarray.pycompat import is_chunked_array\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run("encode_time_chunks(['2000-01-01', '2000-01-02', '2000-01-03'], 'time', 2, 2)  # ('nanoseconds since 1970-01-01', 'proleptic_gregorian', [946684800000000000, 946771200000000000, 946857600000000000], {})") == "('nanoseconds since 1970-01-01', 'proleptic_gregorian', [946684800000000000, 946771200000000000, 946857600000000000], {})"

def test_call_1():
    assert _run("encode_time_chunks(['2000-01-01', '2000-01-02', '2000-01-03'], 'time', 2, 3)  # ('nanoseconds since 1970-01-01', 'proleptic_gregorian', [946684800000000000, 946771200000000000, 946857600000000000], {'time': ((2, 1), (3,))})") == "('nanoseconds since 1970-01-01', 'proleptic_gregorian', [946684800000000000, 946771200000000000, 946857600000000000], {'time': ((2, 1), (3,))})"

def test_call_2():
    assert _run("encode_time_chunks(['2000-01-01', '2000-01-02', '2000-01-03'], 'time', None, 2)  # ('days since 2000-01-01 00:00:00', 'proleptic_gregorian', [0, 1, 2], {'time': ((3,), (2, 1))})") == "('days since 2000-01-01 00:00:00', 'proleptic_gregorian', [0, 1, 2], {'time': ((3,), (2, 1))})"

def test_call_3():
    assert _run("encode_time_chunks(['2000-01-01', '2000-01-02', '2000-01-03'], 'time', None, 3)  # ('days since 2000-01-01 00:00:00', 'proleptic_gregorian', [0, 1, 2], {})") == "('days since 2000-01-01 00:00:00', 'proleptic_gregorian', [0, 1, 2], {})"

def test_call_4():
    assert _run("encode_time_chunks(['2000-01-01', '2000-01-02', '2000-01-03'], 'time', 5, 5)  # ('nanoseconds since 1970-01-01', 'proleptic_gregorian', [946684800000000000, 946771200000000000, 946857600000000000], {})") == "('nanoseconds since 1970-01-01', 'proleptic_gregorian', [946684800000000000, 946771200000000000, 946857600000000000], {})"

def test_call_5():
    assert _run("eager_lazy_agreement(['2000-01-01', '2000-01-02', '2000-01-03'], 2)  # ('days since 2000-01-01 00:00:00', 'proleptic_gregorian', True)") == "('days since 2000-01-01 00:00:00', 'proleptic_gregorian', True)"

def test_call_6():
    assert _run("eager_lazy_agreement(['2000-01-01', '2000-01-02', '2000-01-03'], 1, 'hours since 2000-01-01')  # ('hours since 2000-01-01', 'proleptic_gregorian', True)") == "('hours since 2000-01-01', 'proleptic_gregorian', True)"

def test_call_7():
    assert _run("eager_lazy_agreement(['2000-01-01T00', '2000-01-01T06', '2000-01-01T12'], 2)  # ('hours since 2000-01-01 00:00:00', 'proleptic_gregorian', True)") == "('hours since 2000-01-01 00:00:00', 'proleptic_gregorian', True)"

def test_call_8():
    assert _run("eager_lazy_agreement(['2000-01-01T00', '2000-01-01T12'], 1, 'days since 2000-01-01')  # ('days since 2000-01-01', 'proleptic_gregorian', True)") == "('days since 2000-01-01', 'proleptic_gregorian', True)"

def test_call_9():
    assert _run("default_chunked_units(['s', 'ns'], 1)  # {'s': ('seconds since 1970-01-01', 'int64', 946684800), 'ns': ('nanoseconds since 1970-01-01', 'int64', 946684800000000000)}") == "{'s': ('seconds since 1970-01-01', 'int64', 946684800), 'ns': ('nanoseconds since 1970-01-01', 'int64', 946684800000000000)}"

def test_call_10():
    assert _run("default_chunked_units(['ms', 'us'], 2)  # {'ms': ('milliseconds since 1970-01-01', 'int64', 946684800000), 'us': ('microseconds since 1970-01-01', 'int64', 946684800000000)}") == "{'ms': ('milliseconds since 1970-01-01', 'int64', 946684800000), 'us': ('microseconds since 1970-01-01', 'int64', 946684800000000)}"

def test_call_11():
    assert _run('default_chunked_units([], 1)  # {}') == '{}'
