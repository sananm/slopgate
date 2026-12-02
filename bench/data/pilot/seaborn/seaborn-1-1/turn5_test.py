import importlib

_mod = importlib.import_module('seaborn.categorical_readability')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'from colorsys import rgb_to_hls\nimport matplotlib as mpl\nfrom seaborn.categorical import _CategoricalPlotter\nfrom seaborn.categorical_contrast import fill_edge_contrast\nfrom seaborn.categorical_edges import limiting_hue_level\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run("low_contrast_fills({'g': ['a', 'b', 'c'], 'v': [1, 2, 3], 'h': ['a', 'b', 'c']}, 'g', 'v', hue='h', palette={'a': '#cccccc', 'b': '#333333', 'c': '#ff0000'})  # -> [('b', 0.08)]") == "[('b', 0.08)]"

def test_call_1():
    assert _run("low_contrast_fills({'g': ['a', 'b', 'c'], 'v': [1, 2, 3], 'h': ['a', 'b', 'c']}, 'g', 'v', hue='h', palette={'a': '#cccccc', 'b': '#333333', 'c': '#ff0000'}, color='#ffffff', threshold=0.5)  # -> [('b', 0.08), ('c', 0.38)]") == "[('b', 0.08), ('c', 0.38)]"

def test_call_2():
    assert _run("low_contrast_fills({'g': ['a', 'b'], 'v': [1, 2]}, 'g', 'v', color='#666666', threshold=0.2)  # -> [(None, 0.16)]") == '[(None, 0.16)]'

def test_call_3():
    assert _run("low_contrast_fills({'g': ['a', 'b'], 'v': [1, 2]}, 'g', 'v', color='#666666', saturation=0.2, threshold=0.15)  # -> []") == '[]'

def test_call_4():
    assert _run("low_contrast_fills({'g': ['a', 'b'], 'v': [1, 2]}, 'g', 'v', threshold=0.2)  # -> [(None, 0.1655)]") == '[(None, 0.1655)]'

def test_call_5():
    assert _run("readability_summary({'g': ['a', 'b', 'c'], 'v': [1, 2, 3], 'h': ['a', 'b', 'c']}, 'g', 'v', 'h', palette=['#cccccc', '#333333', '#ff0000'], hue_order=['c', 'b', 'a'], threshold=0.5)  # -> {'gray': 0.12, 'limiting': 'b', 'flagged': ['b', 'a']}") == "{'gray': 0.12, 'limiting': 'b', 'flagged': ['b', 'a']}"

def test_call_6():
    assert _run("readability_summary({'g': ['a', 'b', 'c'], 'v': [1, 2, 3], 'h': ['a', 'b', 'c']}, 'g', 'v', 'h', palette={'c': '#cccccc', 'b': '#333333', 'a': '#333333'})  # -> {'gray': 0.12, 'limiting': 'b', 'flagged': ['b', 'a']}") == "{'gray': 0.12, 'limiting': 'b', 'flagged': ['b', 'a']}"

def test_call_7():
    assert _run("readability_summary({'g': ['a', 'b', 'c'], 'v': [1, 2, 3], 'h': ['a', 'b', 'c']}, 'g', 'v', 'h', palette=['#999999', '#cccccc', '#ffffff'], fill=False)  # -> {'gray': 0.36, 'limiting': 'a', 'flagged': []}") == "{'gray': 0.36, 'limiting': 'a', 'flagged': []}"

def test_call_8():
    assert _run("readability_summary({'g': ['a', 'b'], 'v': [1, 2]}, 'g', 'v', None)  # -> None") == 'None'

def test_call_9():
    assert _run("rank_palette_readability({'light': ['#cccccc', '#999999'], 'dark': ['#333333', '#ffffff'], 'mid': ['#666666']})  # -> [('light', 0.24), ('mid', 0.16), ('dark', 0.08)]") == "[('light', 0.24), ('mid', 0.16), ('dark', 0.08)]"

def test_call_10():
    assert _run("rank_palette_readability({'b': ['#666666'], 'a': ['#666666', '#666666'], 'z': []})  # -> [('a', 0.16), ('b', 0.16)]") == "[('a', 0.16), ('b', 0.16)]"

def test_call_11():
    assert _run("rank_palette_readability({'r': ['#ff0000']}, saturation=0.3)  # -> [('r', 0.2)]") == "[('r', 0.2)]"

def test_call_12():
    assert _run('rank_palette_readability({})  # -> []') == '[]'
