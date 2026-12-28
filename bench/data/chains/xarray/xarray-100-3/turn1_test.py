import importlib

_mod = importlib.import_module('xarray.core.arithmetic_attrs')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'import xarray as xr\nfrom xarray.structure.merge import merge_attrs\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run('conflicting_attrs([{"units": "m", "source": "a"}, {"units": "m", "source": "b"}])  # [(\'source\', 1)]') == "[('source', 1)]"

def test_call_1():
    assert _run('conflicting_attrs([{"fill": float("nan")}, {"fill": float("nan")}])  # []') == '[]'

def test_call_2():
    assert _run('conflicting_attrs([{"a": 1, "b": 2}, {"a": 2}, {"a": 1, "b": 2}])  # [(\'a\', 1)]') == "[('a', 1)]"

def test_call_3():
    assert _run('conflicting_attrs([{"scale": 1}, {"scale": 1.0}, {"scale": True}])  # []') == '[]'

def test_call_4():
    assert _run('conflicting_attrs([{"flags": [1, 2]}, {"flags": [1, 3]}, {"x": 0}])  # [(\'flags\', 1)]') == "[('flags', 1)]"

def test_call_5():
    assert _run('conflicting_attrs([{"k": "v"}])  # []') == '[]'

def test_call_6():
    assert _run('attr_conflict_report({"t": {"units": "K", "src": "a"}, "p": {"units": "Pa"}}, {"p": {"units": "hPa"}, "t": {"units": "K", "src": "b"}})  # {\'t\': [\'src\'], \'p\': [\'units\']}') == "{'t': ['src'], 'p': ['units']}"

def test_call_7():
    assert _run('attr_conflict_report({"a": {"u": 1}, "b": {"u": 2}}, {"c": {"u": 3}, "a": {"u": 9}}, join="outer")  # {\'a\': [\'u\'], \'b\': [], \'c\': []}') == "{'a': ['u'], 'b': [], 'c': []}"

def test_call_8():
    assert _run('attr_conflict_report({"a": {}, "b": {}}, {"c": {"u": 3}}, join="inner")  # {}') == '{}'

def test_call_9():
    assert _run('attr_conflict_report({"a": {"u": 1}, "b": {}}, {"c": {"w": 0}, "a": {"u": 1}}, join="right")  # {\'a\': [], \'c\': []}') == "{'a': [], 'c': []}"

def test_call_10():
    assert _run('inplace_attr_outcome({"t": {"units": "K", "src": "a"}}, {"t": {"units": "K", "src": "b"}}, {"title": "run1"})  # ({}, {\'t\': {\'units\': \'K\'}})') == "({}, {'t': {'units': 'K'}})"

def test_call_11():
    assert _run('inplace_attr_outcome({"t": {"units": "K"}}, {"t": {"long_name": "temp"}}, {"title": "run1"}, keep_attrs=False)  # ({}, {\'t\': {}})') == "({}, {'t': {}})"

def test_call_12():
    assert _run('inplace_attr_outcome({"t": {}, "q": {}}, {"t": {}}, {})  # \'ValueError\'') == "'ValueError'"

def test_call_13():
    assert _run('inplace_attr_outcome({"t": {"a": 1}, "q": {"b": 2}}, {"q": {"b": 2, "c": 3}, "t": {"a": 2}}, {"title": "x"})  # ({}, {\'t\': {}, \'q\': {\'b\': 2, \'c\': 3}})') == "({}, {'t': {}, 'q': {'b': 2, 'c': 3}})"
