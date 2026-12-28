import importlib

_mod = importlib.import_module('sphinx.domains.python._target_preview')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'import itertools\nfrom collections.abc import Iterable\nfrom types import SimpleNamespace\nfrom sphinx import addnodes\nfrom sphinx.domains.python import ModuleEntry, ObjectEntry, PythonDomain\nfrom sphinx.domains.python._object import PyObject, py_sig_re\nfrom sphinx.locale import _\nfrom sphinx.util.nodes import make_id\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run("qualify_signature('parse(text) -> int', 'pkg.util')  # ('parse', None, 'pkg.util.parse')") == "('parse', None, 'pkg.util.parse')"

def test_call_1():
    assert _run("qualify_signature('Parser.feed(data)', 'pkg')  # ('Parser.feed', 'Parser.', 'Parser.feed')") == "('Parser.feed', 'Parser.', 'Parser.feed')"

def test_call_2():
    assert _run("qualify_signature('feed(data)', 'pkg', 'Parser')  # ('Parser.feed', None, 'feed')") == "('Parser.feed', None, 'feed')"

def test_call_3():
    assert _run("qualify_signature('Parser.feed(data)', None, 'Parser')  # ('Parser.feed', '', 'feed')") == "('Parser.feed', '', 'feed')"

def test_call_4():
    assert _run("qualify_signature('Inner.go()', 'm', 'Outer')  # ('Outer.Inner.go', 'Inner.', 'Inner.go')") == "('Outer.Inner.go', 'Inner.', 'Inner.go')"

def test_call_5():
    assert _run("qualify_signature('parse(text)', 'pkg.util', add_module_names=False)  # ('parse', None, 'parse')") == "('parse', None, 'parse')"

def test_call_6():
    assert _run("qualify_signature('not a sig')  # None") == 'None'

def test_call_7():
    assert _run("function_index_entry('parse(text)', 'pkg.util')  # ('single', 'parse() (in module pkg.util)', 'pkg.util.parse')") == "('single', 'parse() (in module pkg.util)', 'pkg.util.parse')"

def test_call_8():
    assert _run("function_index_entry('parse(text)')  # ('pair', 'built-in function; parse()', 'parse')") == "('pair', 'built-in function; parse()', 'parse')"

def test_call_9():
    assert _run("function_index_entry('_helper()')  # ('pair', 'built-in function; _helper()', 'helper')") == "('pair', 'built-in function; _helper()', 'helper')"

def test_call_10():
    assert _run("function_index_entry('parse()', 'pkg', taken_ids=['pkg.parse'])  # ('single', 'parse() (in module pkg)', 'id0')") == "('single', 'parse() (in module pkg)', 'id0')"

def test_call_11():
    assert _run("function_index_entry('Codec.encode(x)', 'pkg')  # ('single', 'Codec.encode() (in module pkg)', 'pkg.Codec.encode')") == "('single', 'Codec.encode() (in module pkg)', 'pkg.Codec.encode')"

def test_call_12():
    assert _run("stale_targets({'a.f': ('intro', 'a.f', 'function', False), 'b.g': ('api', 'b.g', 'function', False), 'a.F': ('intro', 'a.f', 'function', True)}, {'a': 'intro', 'b': 'api'}, 'intro')  # ['a.f', 'a.F', 'a']") == "['a.f', 'a.F', 'a']"

def test_call_13():
    assert _run("stale_targets({}, {'a': 'x'}, 'y')  # []") == '[]'
