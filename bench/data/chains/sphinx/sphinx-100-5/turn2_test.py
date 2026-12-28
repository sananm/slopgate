import importlib

_mod = importlib.import_module('sphinx.builders.html.builder_asset_probe')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'from types import SimpleNamespace\nfrom sphinx.builders.html import StandaloneHTMLBuilder, convert_html_css_files, convert_html_js_files\nfrom sphinx.builders.html.asset_order import ordered_stylesheets\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run("builder_stylesheets(None, ['basic.css', 'nature.css'], [], []) == [('_static/pygments.css', 200), ('_static/basic.css', 200), ('_static/nature.css', 200)]") == 'True'

def test_call_1():
    assert _run("builder_stylesheets(None, None, [], []) == [('_static/pygments.css', 200), ('_static/default.css', 200)]") == 'True'

def test_call_2():
    assert _run("builder_stylesheets('custom.css', ['basic.css'], [], ['extra.css']) == [('_static/pygments.css', 200), ('_static/custom.css', 200), ('_static/extra.css', 800)]") == 'True'

def test_call_3():
    assert _run("builder_stylesheets(['a.css', 'b.css'], None, [('ext.css', {})], [], dark_mode=True) == [('_static/pygments.css', 200), ('_static/pygments_dark.css', 200), ('_static/a.css', 200), ('_static/b.css', 200), ('_static/ext.css', 500)]") == 'True'

def test_call_4():
    assert _run("builder_stylesheets(None, ['basic.css'], [('ext.css', {'priority': 900})], ['https://cdn.example.com/x.css', ('early.css', {'priority': 100})]) == [('_static/early.css', 100), ('_static/pygments.css', 200), ('_static/basic.css', 200), ('https://cdn.example.com/x.css', 800), ('_static/ext.css', 900)]") == 'True'

def test_call_5():
    assert _run("builder_stylesheets(None, ['basic.css'], [('basic.css', {'priority': 200})], ['pygments.css']) == [('_static/pygments.css', 200), ('_static/basic.css', 200), ('_static/pygments.css', 800)]") == 'True'

def test_call_6():
    assert _run("builder_scripts([], []) == [('_static/documentation_options.js', 200), ('_static/doctools.js', 200), ('_static/sphinx_highlight.js', 200)]") == 'True'

def test_call_7():
    assert _run("builder_scripts([('ext.js', {}), (None, {'body': 'var x = 1;'})], ['user.js'], translations=True) == [('_static/documentation_options.js', 200), ('_static/doctools.js', 200), ('_static/sphinx_highlight.js', 200), ('_static/ext.js', 500), ('', 500), ('_static/translations.js', 500), ('_static/user.js', 800)]") == 'True'

def test_call_8():
    assert _run("builder_scripts([], [('https://cdn.example.com/m.js', {'async': 'async'}), ('early.js', {'priority': 0})]) == [('_static/early.js', 0), ('_static/documentation_options.js', 200), ('_static/doctools.js', 200), ('_static/sphinx_highlight.js', 200), ('https://cdn.example.com/m.js', 800)]") == 'True'

def test_call_9():
    assert _run("builder_scripts([('doctools.js', {'priority': 200})], ['doctools.js']) == [('_static/documentation_options.js', 200), ('_static/doctools.js', 200), ('_static/sphinx_highlight.js', 200), ('_static/doctools.js', 800)]") == 'True'

def test_call_10():
    assert _run("repeated_stylesheets(['basic.css'], [('basic.css', {'priority': 200})], ['pygments.css', ('basic.css', {'media': 'print'})]) == [('_static/pygments.css', (200, 800)), ('_static/basic.css', (200, 800))]") == 'True'

def test_call_11():
    assert _run("repeated_stylesheets(['basic.css'], [], []) == []") == 'True'

def test_call_12():
    assert _run("repeated_stylesheets([], [('pygments_dark.css', {'priority': 200})], [], dark_mode=True) == [('_static/pygments_dark.css', (200, 200))]") == 'True'
