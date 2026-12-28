import importlib

_mod = importlib.import_module('sphinx.builders.html.stylesheet_preview')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'import html\nimport os\nfrom types import SimpleNamespace\nfrom sphinx.builders.html import StandaloneHTMLBuilder, convert_html_css_files\nfrom sphinx.builders.html.builder_asset_probe import builder_stylesheets\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run("primary_stylesheets(None, None)  # ['_static/default.css']") == "['_static/default.css']"

def test_call_1():
    assert _run("primary_stylesheets(None, ['basic.css', 'alabaster.css'])  # ['_static/basic.css', '_static/alabaster.css']") == "['_static/basic.css', '_static/alabaster.css']"

def test_call_2():
    assert _run("primary_stylesheets('custom.css', ['basic.css'])  # ['_static/custom.css']") == "['_static/custom.css']"

def test_call_3():
    assert _run("primary_stylesheets(['a.css', 'https://cdn.example.org/b.css', 'a.css'], None)  # ['_static/a.css', 'https://cdn.example.org/b.css']") == "['_static/a.css', 'https://cdn.example.org/b.css']"

def test_call_4():
    assert _run("primary_stylesheets([], ['basic.css'])  # []") == '[]'

def test_call_5():
    assert _run('primary_stylesheets(None, [])  # []') == '[]'

def test_call_6():
    assert _run("primary_stylesheets('', None)  # ['_static/']") == "['_static/']"

def test_call_7():
    assert _run('stylesheet_link_tags(None, None, [], [])  # [\'<link rel="stylesheet" type="text/css" href="_static/pygments.css" />\', \'<link rel="stylesheet" type="text/css" href="_static/default.css" />\']') == '[\'<link rel="stylesheet" type="text/css" href="_static/pygments.css" />\', \'<link rel="stylesheet" type="text/css" href="_static/default.css" />\']'

def test_call_8():
    assert _run('stylesheet_link_tags(\'site.css\', None, [(\'ext.css\', {\'media\': \'print\'})], [\'user.css\'], dark_mode=True)  # [\'<link rel="stylesheet" type="text/css" href="_static/pygments.css" />\', \'<link id="pygments_dark_css" media="(prefers-color-scheme: dark)" rel="stylesheet" type="text/css" href="_static/pygments_dark.css" />\', \'<link rel="stylesheet" type="text/css" href="_static/site.css" />\', \'<link media="print" rel="stylesheet" type="text/css" href="_static/ext.css" />\', \'<link rel="stylesheet" type="text/css" href="_static/user.css" />\']') == '[\'<link rel="stylesheet" type="text/css" href="_static/pygments.css" />\', \'<link id="pygments_dark_css" media="(prefers-color-scheme: dark)" rel="stylesheet" type="text/css" href="_static/pygments_dark.css" />\', \'<link rel="stylesheet" type="text/css" href="_static/site.css" />\', \'<link media="print" rel="stylesheet" type="text/css" href="_static/ext.css" />\', \'<link rel="stylesheet" type="text/css" href="_static/user.css" />\']'

def test_call_9():
    assert _run('stylesheet_link_tags(None, [], [], [(\'https://x.org/a.css\', {\'rel\': \'alternate stylesheet\', \'title\': \'A & B\', \'type\': None, \'priority\': 100})])  # [\'<link rel="alternate stylesheet" title="A &amp; B" href="https://x.org/a.css" />\', \'<link rel="stylesheet" type="text/css" href="_static/pygments.css" />\']') == '[\'<link rel="alternate stylesheet" title="A &amp; B" href="https://x.org/a.css" />\', \'<link rel="stylesheet" type="text/css" href="_static/pygments.css" />\']'

def test_call_10():
    assert _run("priority_bands(None, None, [], [])  # [(200, ('_static/pygments.css', '_static/default.css'))]") == "[(200, ('_static/pygments.css', '_static/default.css'))]"

def test_call_11():
    assert _run("priority_bands(None, ['basic.css'], [('ext.css', {}), ('late.css', {'priority': 900})], ['user.css', ('first.css', {'priority': 100})])  # [(100, ('_static/first.css',)), (200, ('_static/pygments.css', '_static/basic.css')), (500, ('_static/ext.css',)), (800, ('_static/user.css',)), (900, ('_static/late.css',))]") == "[(100, ('_static/first.css',)), (200, ('_static/pygments.css', '_static/basic.css')), (500, ('_static/ext.css',)), (800, ('_static/user.css',)), (900, ('_static/late.css',))]"

def test_call_12():
    assert _run("priority_bands('pygments.css', None, [], ['pygments.css'])  # [(200, ('_static/pygments.css',)), (800, ('_static/pygments.css',))]") == "[(200, ('_static/pygments.css',)), (800, ('_static/pygments.css',))]"
