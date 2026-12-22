import importlib

_mod = importlib.import_module('sphinx.domains.python._attribute_preview')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'import itertools\nfrom collections.abc import Iterable\nfrom types import SimpleNamespace\nfrom sphinx import addnodes\nfrom sphinx.domains.python import PyAttribute, PyFunction\nfrom sphinx.domains.python._object import PyObject, py_sig_re\nfrom sphinx.domains.python._target_preview import qualify_signature, stale_targets\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run("attribute_heading('timeout', 'int', '30', module='net.client')  # 'net.client.timeout: int = 30'") == "'net.client.timeout: int = 30'"

def test_call_1():
    assert _run("attribute_heading('timeout', 'int', None, module='net.client', current_class='Session')  # 'timeout: int'") == "'timeout: int'"

def test_call_2():
    assert _run("attribute_heading('Session.retries', 'typing.Optional[int]', module='net', add_module_names=False)  # 'Session.retries: Optional[int]'") == "'Session.retries: Optional[int]'"

def test_call_3():
    assert _run('attribute_heading(\'VERSION\', value="\'1.0\'")  # "VERSION = \'1.0\'"') == '"VERSION = \'1.0\'"'

def test_call_4():
    assert _run("attribute_heading('x: int')  # None") == 'None'

def test_call_5():
    assert _run("attribute_targets('retries', module='net', current_class='Session')  # ([('net.Session.retries', 'net.Session.retries', False)], [('single', 'retries (net.Session attribute)', 'net.Session.retries')])") == "([('net.Session.retries', 'net.Session.retries', False)], [('single', 'retries (net.Session attribute)', 'net.Session.retries')])"

def test_call_6():
    assert _run("attribute_targets('_cache', taken_ids=['cache'])  # ([('_cache', 'id0', False)], [('single', '_cache', 'id0')])") == "([('_cache', 'id0', False)], [('single', '_cache', 'id0')])"

def test_call_7():
    assert _run("attribute_targets('limit', module='net', canonical='net._impl.limit')  # ([('net.limit', 'net.limit', False), ('net._impl.limit', 'net.limit', True)], [('single', 'limit (in module net)', 'net.limit')])") == "([('net.limit', 'net.limit', False), ('net._impl.limit', 'net.limit', True)], [('single', 'limit (in module net)', 'net.limit')])"

def test_call_8():
    assert _run("attribute_targets('a b')  # None") == 'None'

def test_call_9():
    assert _run("function_reread_losses({'api': ['connect(host, port)', 'close()'], 'guide': ['helper()']}, 'api', module='net')  # [('net.connect', 'net.connect'), ('net.close', 'net.close'), ('net', 'module-net')]") == "[('net.connect', 'net.connect'), ('net.close', 'net.close'), ('net', 'module-net')]"

def test_call_10():
    assert _run("function_reread_losses({'api': ['connect()'], 'guide': ['connect()', 'connect()']}, 'guide', module='net')  # [('net.connect', 'id0')]") == "[('net.connect', 'id0')]"

def test_call_11():
    assert _run("function_reread_losses({'api': ['connect()'], 'guide': ['connect()']}, 'api', module='net')  # [('net', 'module-net')]") == "[('net', 'module-net')]"

def test_call_12():
    assert _run("function_reread_losses({'misc': ['_private()', 'bad sig!']}, 'misc')  # [('_private', 'private')]") == "[('_private', 'private')]"
