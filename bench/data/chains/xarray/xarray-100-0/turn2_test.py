import importlib

_mod = importlib.import_module('xarray.core.coord_index_preview')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'import xarray as xr\nfrom xarray.core.coord_arithmetic_preview import merged_coord_layout\nfrom xarray.core.coordinates import create_coords_with_default_indexes\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run('coord_index_flags(xr.DataArray([1, 2], dims="x", coords={"x": [10, 20], "lbl": ("x", ["a", "b"])}), None)  # -> [(\'x\', True), (\'lbl\', False)]') == "[('x', True), ('lbl', False)]"

def test_call_1():
    assert _run('coord_index_flags(xr.DataArray([1, 2], dims="x", coords={"x": [0, 1], "t": 0}), xr.DataArray([3, 4], dims="x", coords={"x": [0, 1], "t": 1}))  # -> [(\'x\', True)]') == "[('x', True)]"

def test_call_2():
    assert _run('coord_index_flags(xr.DataArray([1, 2], dims="x", coords={"x": [0, 1], "p": ("x", [1, 2])}), xr.DataArray([3, 4], dims="x", coords={"x": [0, 1], "q": 5}))  # -> [(\'x\', True), (\'p\', False), (\'q\', False)]') == "[('x', True), ('p', False), ('q', False)]"

def test_call_3():
    assert _run('coord_index_flags(xr.DataArray([1, 2], dims="x", coords={"x": [0, 1], "p": ("x", [1, 2])}), xr.DataArray([3, 4], dims="x", coords={"x": [0, 1], "q": 5}), reflexive=True)  # -> [(\'x\', True), (\'q\', False), (\'p\', False)]') == "[('x', True), ('q', False), ('p', False)]"

def test_call_4():
    assert _run('coord_index_flags(xr.DataArray([1, 2], dims="x", coords={"h": 2}), xr.DataArray([1, 2], dims="x", coords={"h": ("x", [2, 2])}))  # -> [(\'h\', False)]') == "[('h', False)]"

def test_call_5():
    assert _run('default_index_map({"x": [1, 2], "y": ("x", [3, 4]), "t": 0})  # -> {\'x\': \'PandasIndex\', \'y\': None, \'t\': None}') == "{'x': 'PandasIndex', 'y': None, 't': None}"

def test_call_6():
    assert _run('default_index_map({"x": ("y", [1, 2])})  # -> {\'x\': None}') == "{'x': None}"

def test_call_7():
    assert _run('default_index_map({"z": xr.DataArray([1, 2], dims="z", coords={"z": [5, 6], "w": ("z", [0, 1])})})  # -> {\'z\': \'PandasIndex\', \'w\': None}') == "{'z': 'PandasIndex', 'w': None}"

def test_call_8():
    assert _run('default_index_map({})  # -> {}') == '{}'

def test_call_9():
    assert _run('planned_coord_layout(xr.DataArray([1, 2], dims="x", coords={"x": [0, 1]}), {"x": [0, 1], "lat": ("x", [5.0, 6.0], {"units": "deg"})})  # -> {\'x\': ((\'x\',), None, True), \'lat\': ((\'x\',), \'deg\', False)}') == "{'x': (('x',), None, True), 'lat': (('x',), 'deg', False)}"

def test_call_10():
    assert _run('planned_coord_layout(xr.DataArray([1, 2], dims="x", coords={"h": ((), 2, {"units": "m"})}), {"h": ("x", [2, 2])})  # -> {\'h\': ((\'x\',), \'m\', False)}') == "{'h': (('x',), 'm', False)}"

def test_call_11():
    assert _run('planned_coord_layout(xr.DataArray([1, 2], dims="x", coords={"h": ((), 2, {"units": "m"})}), {"h": ("x", [2, 2])}, reflexive=True)  # -> {\'h\': ((\'x\',), None, False)}') == "{'h': (('x',), None, False)}"

def test_call_12():
    assert _run('planned_coord_layout(xr.DataArray([1], dims="x", coords={"x": [3]}), {})  # -> {\'x\': ((\'x\',), None, True)}') == "{'x': (('x',), None, True)}"
