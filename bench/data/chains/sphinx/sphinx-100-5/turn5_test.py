import importlib

_mod = importlib.import_module('sphinx.builders.html.builder_highlight_assets')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'import os\nfrom types import SimpleNamespace\nfrom sphinx.builders import Builder\nfrom sphinx.builders.dirhtml import DirectoryHTMLBuilder\nfrom sphinx.builders.html import StandaloneHTMLBuilder, convert_html_js_files\nfrom sphinx.builders.html.builder_page_styles import page_stylesheets\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run("highlight_styles(None) == ('SphinxStyle', None)") == 'True'

def test_call_1():
    assert _run("highlight_styles(None, {}) == ('NoneStyle', None)") == 'True'

def test_call_2():
    assert _run("highlight_styles(None, {'pygments_style_default': 'friendly', 'pygments_style_dark': 'monokai'}) == ('FriendlyStyle', 'MonokaiStyle')") == 'True'

def test_call_3():
    assert _run("highlight_styles('', {'pygments_style_default': 'friendly'}) == ('SphinxStyle', None)") == 'True'

def test_call_4():
    assert _run("highlight_styles('sphinx.pygments_styles.PyramidStyle', {'pygments_style_dark': 'native'}) == ('PyramidStyle', 'NativeStyle')") == 'True'

def test_call_5():
    assert _run("themed_stylesheets('html', {}) == [('_static/pygments.css', 200), ('_static/default.css', 200)]") == 'True'

def test_call_6():
    assert _run("themed_stylesheets('html', {'html_css_files': ['custom.css']}, {'stylesheets': ['alabaster.css'], 'pygments_style_dark': 'monokai'}) == [('_static/pygments.css', 200), ('_static/pygments_dark.css', 200), ('_static/alabaster.css', 200), ('_static/custom.css', 800)]") == 'True'

def test_call_7():
    assert _run("themed_stylesheets('dirhtml', {'pygments_style': 'friendly', 'dirhtml_css_files': [('d.css', {'priority': 100})]}, {'stylesheets': [], 'pygments_style_dark': 'native'}) == [('_static/d.css', 100), ('_static/pygments.css', 200), ('_static/pygments_dark.css', 200)]") == 'True'

def test_call_8():
    assert _run("page_scripts('html', {}) == [('_static/documentation_options.js', 200), ('_static/doctools.js', 200), ('_static/sphinx_highlight.js', 200)]") == 'True'

def test_call_9():
    assert _run("page_scripts('html', {'html_js_files': ['doctools.js', ('https://cdn.example.com/x.js', {'defer': 'defer'}), (None, {'body': 'var a = 1;'})]}, translations=True) == [('_static/documentation_options.js', 200), ('_static/doctools.js', 200), ('_static/sphinx_highlight.js', 200), ('_static/translations.js', 500), ('_static/doctools.js', 800), ('https://cdn.example.com/x.js', 800), ('', 800)]") == 'True'

def test_call_10():
    assert _run("page_scripts('dirhtml', {'html_js_files': ['a.js'], 'dirhtml_js_files': [('b.js', {'priority': 100}), ('b.js', {'priority': 100})]}) == [('_static/b.js', 100), ('_static/documentation_options.js', 200), ('_static/doctools.js', 200), ('_static/sphinx_highlight.js', 200)]") == 'True'

def test_call_11():
    assert _run("page_scripts('epub', {'html_js_files': [('e.js', {'priority': 900}), 'e.js']}) == [('_static/documentation_options.js', 200), ('_static/doctools.js', 200), ('_static/sphinx_highlight.js', 200), ('_static/e.js', 800), ('_static/e.js', 900)]") == 'True'
