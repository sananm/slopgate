import importlib

_mod = importlib.import_module('seaborn.legend_inspection')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'import numpy as np\nimport pandas as pd\nimport matplotlib as mpl\nfrom matplotlib.figure import Figure\nfrom seaborn.categorical import stripplot\nfrom seaborn.utils import locator_to_legend_entries, move_legend\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run("numeric_legend_entries([1, 2, 3])  # -> [(1.0, '1'), (2.0, '2'), (3.0, '3')]") == "[(1.0, '1'), (2.0, '2'), (3.0, '3')]"

def test_call_1():
    assert _run("numeric_legend_entries([0.5, 1.5, None, 1.5])  # -> [(0.5, '0.5'), (1.5, '1.5')]") == "[(0.5, '0.5'), (1.5, '1.5')]"

def test_call_2():
    assert _run("numeric_legend_entries(list(range(0, 101, 10)))  # -> [(0.0, '0'), (20.0, '20'), (40.0, '40'), (60.0, '60'), (80.0, '80'), (100.0, '100')]") == "[(0.0, '0'), (20.0, '20'), (40.0, '40'), (60.0, '60'), (80.0, '80'), (100.0, '100')]"

def test_call_3():
    assert _run("numeric_legend_entries(list(range(0, 31, 10)), verbosity='full')  # -> [(0.0, '0'), (10.0, '10'), (20.0, '20'), (30.0, '30')]") == "[(0.0, '0'), (10.0, '10'), (20.0, '20'), (30.0, '30')]"

def test_call_4():
    assert _run("numeric_legend_entries([1.0, 2.0, 3.0], verbosity='brief')  # -> [(1.0, '1.0'), (1.5, '1.5'), (2.0, '2.0'), (2.5, '2.5'), (3.0, '3.0')]") == "[(1.2000000000000002, '1.2'), (1.6, '1.6'), (2.0, '2.0'), (2.4000000000000004, '2.4'), (2.8, '2.8')]"

def test_call_5():
    assert _run("numeric_legend_entries([1, 10, 100, 1000], verbosity='brief', log=True)  # -> [(1.0, '1'), (10.0, '10'), (100.0, '100'), (1000.0, '1000')]") == "[(1.0, '1'), (10.0, '10'), (100.0, '100'), (1000.0, '1000')]"

def test_call_6():
    assert _run('numeric_legend_entries([None, None])  # -> []') == '[]'

def test_call_7():
    assert _run('numeric_legend_entries([1, 2, 3], verbosity=False)  # -> []') == '[]'

def test_call_8():
    assert _run("categorical_legend_labels({'g': ['a', 'b', 'a', 'b'], 'v': [1, 2, 3, 4], 'c': ['x', 'x', 'y', 'y']}, 'g', 'v', 'c')  # -> ('c', ['x', 'y'])") == "('c', ['x', 'y'])"

def test_call_9():
    assert _run("categorical_legend_labels({'g': ['a', 'b', 'a', 'b'], 'v': [1, 2, 3, 4], 'c': ['x', 'x', 'y', 'y']}, 'g', 'v', 'c', legend=False)  # -> None") == 'None'

def test_call_10():
    assert _run("categorical_legend_labels({'g': list('abababababa'), 'v': list(range(11)), 'n': list(range(0, 101, 10))}, 'g', 'v', 'n')  # -> ('n', ['0', '20', '40', '60', '80', '100'])") == "('n', ['0', '20', '40', '60', '80', '100'])"

def test_call_11():
    assert _run("relocated_legend({'g': ['a', 'b', 'a', 'b'], 'v': [1, 2, 3, 4], 'c': ['x', 'x', 'y', 'y']}, 'g', 'v', 'c', 'upper left', title='Group', labels=['X', 'Y'])  # -> ('Group', ['X', 'Y'], True)") == "('Group', ['X', 'Y'], True)"

def test_call_12():
    assert _run("relocated_legend({'g': ['a', 'b', 'a', 'b'], 'v': [1, 2, 3, 4], 'c': ['x', 'x', 'y', 'y']}, 'g', 'v', 'c', 'lower right', frameon=False)  # -> ('c', ['x', 'y'], False)") == "('c', ['x', 'y'], False)"

def test_call_13():
    assert _run("relocated_legend({'g': ['a', 'b'], 'v': [1, 2]}, 'g', 'v', None, 'center')  # -> None") == 'None'
