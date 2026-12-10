import importlib

_mod = importlib.import_module('xarray.core.coord_index_variables')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'import pandas as pd\nfrom xarray.core.coord_index_preview import default_index_map\nfrom xarray.core.coordinates import create_coords_with_default_indexes\nfrom xarray.core.indexes import PandasIndex, create_default_index_implicit\nfrom xarray.core.variable import as_variable\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run("implicit_index_variables('x', [1, 2, 3])  # -> [('x', ('x',), 'int64')]") == "[('x', ('x',), 'int64')]"

def test_call_1():
    assert _run("implicit_index_variables('x', ['a', 'b'])  # -> [('x', ('x',), '<U1')]") == "[('x', ('x',), '<U1')]"

def test_call_2():
    assert _run("implicit_index_variables('x', ('y', [1.0, 2.0]))  # -> []") == '[]'

def test_call_3():
    assert _run("implicit_index_variables('t', 5)  # -> []") == '[]'

def test_call_4():
    assert _run("implicit_index_variables('x', __import__('pandas').MultiIndex.from_arrays([[1, 2], [3, 4]]))  # -> [('x', ('x',), 'object'), ('x_level_0', ('x',), 'int64'), ('x_level_1', ('x',), 'int64')]") == "[('x', ('x',), 'object'), ('x_level_0', ('x',), 'int64'), ('x_level_1', ('x',), 'int64')]"

def test_call_5():
    assert _run("coord_index_layout({'x': [10, 20], 't': 5, 'lat': ('x', [1.5, 2.5])})  # -> {'x': ('PandasIndex', ('x',), 'int64'), 't': (None, (), 'int64'), 'lat': (None, ('x',), 'float64')}") == "{'x': ('PandasIndex', ('x',), 'int64'), 't': (None, (), 'int64'), 'lat': (None, ('x',), 'float64')}"

def test_call_6():
    assert _run('coord_index_layout({})  # -> {}') == '{}'

def test_call_7():
    assert _run("coord_index_layout({'x': __import__('pandas').MultiIndex.from_arrays([[1, 2], ['a', 'b']], names=['n', 's'])})  # -> {'x': ('PandasMultiIndex', ('x',), 'object'), 'n': ('PandasMultiIndex', ('x',), 'int64'), 's': ('PandasMultiIndex', ('x',), 'object')}") == "{'x': ('PandasMultiIndex', ('x',), 'object'), 'n': ('PandasMultiIndex', ('x',), 'int64'), 's': ('PandasMultiIndex', ('x',), 'object')}"

def test_call_8():
    assert _run("coord_index_layout({'x': __import__('xarray').DataArray([1, 2], dims='x', coords={'lbl': ('x', [5, 6])})})  # -> {'lbl': (None, ('x',), 'int64'), 'x': ('PandasIndex', ('x',), 'int64')}") == "{'lbl': (None, ('x',), 'int64'), 'x': ('PandasIndex', ('x',), 'int64')}"

def test_call_9():
    assert _run("pandas_dtype_mismatches({'x': ['a', 'b'], 'y': [1, 2], 't': 0, 'lat': ('x', ['p', 'q'])})  # -> ['x']") == "['x']"

def test_call_10():
    assert _run("pandas_dtype_mismatches({'y': [1.0, 2.0]})  # -> []") == '[]'

def test_call_11():
    assert _run("pandas_dtype_mismatches({'x': __import__('pandas').MultiIndex.from_arrays([[1, 2], [3, 4]])})  # -> []") == '[]'

def test_call_12():
    assert _run("pandas_dtype_mismatches({'s': ('s', ['ab', 'c']), 'z': ('z', [7, 8])})  # -> ['s']") == "['s']"
