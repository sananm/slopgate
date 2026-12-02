import importlib

_mod = importlib.import_module('seaborn.category_axes')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'import numpy as np\nimport pandas as pd\nfrom seaborn._base import categorical_order, infer_orient, variable_type\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run("categorical_axis_levels(x=['b', 'a', 'b'], y=[1, 2, 3])  # ('x', ['b', 'a'])") == "('x', ['b', 'a'])"

def test_call_1():
    assert _run("categorical_axis_levels(x=[1, 2, 3], y=['lo', 'hi', 'lo'])  # ('y', ['lo', 'hi'])") == "('y', ['lo', 'hi'])"

def test_call_2():
    assert _run("categorical_axis_levels(x=[3, 1, None, 3], y=[1, 2, 3, 4])  # ('x', ['1.0', '3.0'])") == "('x', ['1.0', '3.0'])"

def test_call_3():
    assert _run("categorical_axis_levels(x=[True, False, True], y=[0.5, 1.5, 2.5])  # ('x', ['False', 'True'])") == "('x', ['False', 'True'])"

def test_call_4():
    assert _run("categorical_axis_levels(y=[4, 5, 6])  # ('x', [''])") == "('x', [''])"

def test_call_5():
    assert _run("categorical_axis_levels(x=[1, 2, 3], y=[4.0, 5.0, 6.0], orient='h')  # ('y', ['4.0', '5.0', '6.0'])") == "('y', ['4.0', '5.0', '6.0'])"

def test_call_6():
    assert _run("category_positions(x=['b', 'a', None, 'b', 'c'], y=[1, 2, 3, 4, 5])  # [0, 1, None, 0, 2]") == '[0, 1, None, 0, 2]'

def test_call_7():
    assert _run('category_positions(x=[1, 2, 3], y=[5, 6, 7], order=[3, 1])  # [1, None, 0]') == '[1, None, 0]'

def test_call_8():
    assert _run('category_positions(x=[2, None, 1, 2], y=[1, 2, 3, 4])  # [1, None, 0, 1]') == '[1, None, 0, 1]'

def test_call_9():
    assert _run('category_positions(y=[4, 5, 6])  # [0, 0, 0]') == '[0, 0, 0]'

def test_call_10():
    assert _run("category_summary(x=['b', 'a', 'b', 'a', 'c'], y=[1, 2, 3, None, 5])  # [('b', 2, 2.0), ('a', 1, 2.0), ('c', 1, 5.0)]") == "[('b', 2, 2.0), ('a', 1, 2.0), ('c', 1, 5.0)]"

def test_call_11():
    assert _run("category_summary(x=[10, 20, 30], y=['u', 'v', 'u'])  # [('u', 2, 20.0), ('v', 1, 20.0)]") == "[('u', 2, 20.0), ('v', 1, 20.0)]"

def test_call_12():
    assert _run("category_summary(x=['a', 'b'], y=[1, 2], order=['b', 'z', 'a'])  # [('b', 1, 2.0), ('z', 0, None), ('a', 1, 1.0)]") == "[('b', 1, 2.0), ('z', 0, None), ('a', 1, 1.0)]"

def test_call_13():
    assert _run("category_summary(y=[1, 2, 4])  # [('', 3, 2.333)]") == "[('', 3, 2.333)]"
