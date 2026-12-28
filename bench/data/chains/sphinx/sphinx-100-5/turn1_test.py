import importlib

_mod = importlib.import_module('sphinx.builders.html.asset_order')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'import html\nimport posixpath\nfrom types import SimpleNamespace\nfrom sphinx.builders.html import convert_html_css_files, convert_html_js_files\nfrom sphinx.builders.html._assets import _CascadingStyleSheet, _JavaScript\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run("ordered_script_paths([], []) == ['_static/documentation_options.js', '_static/doctools.js', '_static/sphinx_highlight.js']") == 'True'

def test_call_1():
    assert _run("ordered_script_paths([('ext.js', {})], ['custom.js'], translations=True) == ['_static/documentation_options.js', '_static/doctools.js', '_static/sphinx_highlight.js', '_static/ext.js', '_static/translations.js', '_static/custom.js']") == 'True'

def test_call_2():
    assert _run("ordered_script_paths([], [('early.js', {'priority': 100}), 'https://cdn.example/x.js']) == ['_static/early.js', '_static/documentation_options.js', '_static/doctools.js', '_static/sphinx_highlight.js', 'https://cdn.example/x.js']") == 'True'

def test_call_3():
    assert _run("ordered_script_paths([('a.js', {}), ('a.js', {})], ['a.js']) == ['_static/documentation_options.js', '_static/doctools.js', '_static/sphinx_highlight.js', '_static/a.js', '_static/a.js']") == 'True'

def test_call_4():
    assert _run("ordered_script_paths([], [('bad.js',), 'ok.js']) == ['_static/documentation_options.js', '_static/doctools.js', '_static/sphinx_highlight.js', '_static/ok.js']") == 'True'

def test_call_5():
    assert _run("ordered_script_paths([(None, {'body': 'var x=1;'})], []) == ['_static/documentation_options.js', '_static/doctools.js', '_static/sphinx_highlight.js', '']") == 'True'

def test_call_6():
    assert _run("ordered_stylesheets(['basic.css'], [], []) == [('_static/pygments.css', 200), ('_static/basic.css', 200)]") == 'True'

def test_call_7():
    assert _run("ordered_stylesheets([], [], [], dark_mode=True) == [('_static/pygments.css', 200), ('_static/pygments_dark.css', 200)]") == 'True'

def test_call_8():
    assert _run("ordered_stylesheets(['theme.css'], [('ext.css', {'priority': 900})], ['user.css', ('print.css', {'media': 'print'})]) == [('_static/pygments.css', 200), ('_static/theme.css', 200), ('_static/user.css', 800), ('_static/print.css', 800), ('_static/ext.css', 900)]") == 'True'

def test_call_9():
    assert _run("ordered_stylesheets([], [('e.css', {}), ('e.css', {}), ('e.css', {'media': 'print'})], ['https://x.org/a.css']) == [('_static/pygments.css', 200), ('_static/e.css', 500), ('_static/e.css', 500), ('https://x.org/a.css', 800)]") == 'True'

def test_call_10():
    assert _run('stylesheet_attributes(\'a.css\', {}) == \'rel="stylesheet" type="text/css"\'') == 'True'

def test_call_11():
    assert _run('stylesheet_attributes(\'a.css\', {\'media\': \'print\', \'priority\': 900}) == \'media="print" rel="stylesheet" type="text/css"\'') == 'True'

def test_call_12():
    assert _run('stylesheet_attributes(\'a.css\', {\'rel\': \'alternate stylesheet\', \'title\': \'He said "hi"\'}) == \'rel="alternate stylesheet" title="He said &quot;hi&quot;" type="text/css"\'') == 'True'

def test_call_13():
    assert _run('stylesheet_attributes(\'a.css\', {\'type\': None}) == \'rel="stylesheet"\'') == 'True'
