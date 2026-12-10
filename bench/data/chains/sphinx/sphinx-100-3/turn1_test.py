import importlib

_mod = importlib.import_module('sphinx.ext.sectionlabels')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'from docutils import nodes\nfrom docutils.core import publish_doctree\nfrom sphinx.ext.autosectionlabel import get_node_depth\nfrom sphinx.util.nodes import NodeMatcher, clean_astext\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run('label_outline("Intro\\n=====\\n\\nUsage\\n-----\\n\\nDeep\\n~~~~\\n\\nAPI\\n===\\n")  # -> [(0, \'Intro\'), (1, \'Usage\'), (2, \'Deep\'), (0, \'API\')]') == "[(0, 'Intro'), (1, 'Usage'), (2, 'Deep'), (0, 'API')]"

def test_call_1():
    assert _run('label_outline("Intro\\n=====\\n\\nUsage\\n-----\\n\\nDeep\\n~~~~\\n\\nAPI\\n===\\n", maxdepth=2)  # -> [(0, \'Intro\'), (1, \'Usage\'), (0, \'API\')]') == "[(0, 'Intro'), (1, 'Usage'), (0, 'API')]"

def test_call_2():
    assert _run('label_outline("*Fancy* Title\\n=============\\n")  # -> [(0, \'Fancy Title\')]') == "[(0, 'Fancy Title')]"

def test_call_3():
    assert _run('label_outline("No sections here.\\n")  # -> []') == '[]'

def test_call_4():
    assert _run('section_label_names("Intro\\n=====\\n\\nUsage\\n-----\\n", "guide")  # -> [\'intro\', \'usage\']') == "['intro', 'usage']"

def test_call_5():
    assert _run('section_label_names("Intro\\n=====\\n\\nUsage\\n-----\\n", "guide", prefix_document=True)  # -> [\'guide:intro\', \'guide:usage\']') == "['guide:intro', 'guide:usage']"

def test_call_6():
    assert _run('section_label_names("``foo()``  Usage\\n================\\n", "api/ref", prefix_document=True)  # -> [\'api/ref:``foo()`` usage\']') == "['api/ref:``foo()`` usage']"

def test_call_7():
    assert _run('section_label_names("Intro\\n=====\\n\\nUsage\\n-----\\n\\nDeep\\n~~~~\\n\\nAPI\\n===\\n", "x", maxdepth=1)  # -> [\'intro\', \'api\']') == "['intro', 'api']"

def test_call_8():
    assert _run('section_label_names("*Fancy* Title\\n=============\\n", "d")  # -> [\'*fancy* title\']') == "['*fancy* title']"

def test_call_9():
    assert _run('colliding_labels({\'a\': "Intro\\n=====\\n", \'b\': "Intro\\n=====\\n\\nSetup\\n-----\\n"})  # -> {\'intro\': [\'a\', \'b\']}') == "{'intro': ['a', 'b']}"

def test_call_10():
    assert _run('colliding_labels({\'a\': "Intro\\n=====\\n", \'b\': "Intro\\n=====\\n\\nSetup\\n-----\\n"}, prefix_document=True)  # -> {}') == '{}'

def test_call_11():
    assert _run('colliding_labels({\'a\': "Setup\\n=====\\n\\nSetup\\n-----\\n"})  # -> {\'setup\': [\'a\', \'a\']}') == "{'setup': ['a', 'a']}"

def test_call_12():
    assert _run('colliding_labels({\'a\': "Intro\\n=====\\n", \'b\': "INTRO\\n=====\\n"})  # -> {\'intro\': [\'a\', \'b\']}') == "{'intro': ['a', 'b']}"

def test_call_13():
    assert _run('colliding_labels({\'a\': "Top\\n===\\n\\nSetup\\n-----\\n", \'b\': "Other\\n=====\\n\\nSetup\\n-----\\n"}, maxdepth=1)  # -> {}') == '{}'
