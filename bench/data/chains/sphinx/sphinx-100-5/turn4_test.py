import importlib

_mod = importlib.import_module('sphinx.builders.html.builder_page_styles')
_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}
for _line in 'import os\nfrom types import SimpleNamespace\nfrom sphinx.builders import Builder\nfrom sphinx.builders.dirhtml import DirectoryHTMLBuilder\nfrom sphinx.builders.html import StandaloneHTMLBuilder, convert_html_css_files\nfrom sphinx.builders.html.stylesheet_preview import primary_stylesheets\nfrom sphinx.util.osutil import relative_uri\n'.splitlines():
    try:
        exec(_line, _ns)
    except Exception:  # a failing import only fails the calls that need its name
        pass


def _run(call):
    # same evaluation as callrunner.py: the reference's imports, then the module's namespace
    return repr(eval(call, {**_ns, **vars(_mod)}))[:10000]


def test_call_0():
    assert _run("page_stylesheets('html', {}) == [('_static/pygments.css', 200), ('_static/default.css', 200)]") == 'True'

def test_call_1():
    assert _run("page_stylesheets('html', {'html_css_files': ['custom.css', ('print.css', {'media': 'print', 'priority': 300})]}, ['basic.css', 'alabaster.css']) == [('_static/pygments.css', 200), ('_static/basic.css', 200), ('_static/alabaster.css', 200), ('_static/print.css', 300), ('_static/custom.css', 800)]") == 'True'

def test_call_2():
    assert _run("page_stylesheets('epub', {'html_css_files': ['custom.css'], 'epub_css_files': ['epub.css']}, ['epub.css']) == [('_static/pygments.css', 200), ('_static/epub.css', 200), ('_static/epub.css', 800)]") == 'True'

def test_call_3():
    assert _run("page_stylesheets('dirhtml', {'html_style': 'site.css', 'html_css_files': ['https://cdn.example.org/a.css']}, ['basic.css'], dark_mode=True) == [('_static/pygments.css', 200), ('_static/pygments_dark.css', 200), ('_static/site.css', 200), ('https://cdn.example.org/a.css', 800)]") == 'True'

def test_call_4():
    assert _run("page_stylesheets('html', {'html_style': ['a.css', 'a.css'], 'html_css_files': [('a.css', {'priority': 200})]}, []) == [('_static/pygments.css', 200), ('_static/a.css', 200)]") == 'True'

def test_call_5():
    assert _run("page_stylesheets('html', {}, []) == [('_static/pygments.css', 200)]") == 'True'

def test_call_6():
    assert _run("stylesheet_hrefs('index', 'html', {}) == ['_static/pygments.css', '_static/default.css']") == 'True'

def test_call_7():
    assert _run("stylesheet_hrefs('api/core/module', 'html', {'html_css_files': ['https://cdn.example.org/a.css', 'x.css']}, ['basic.css']) == ['../../_static/pygments.css', '../../_static/basic.css', 'https://cdn.example.org/a.css', '../../_static/x.css']") == 'True'

def test_call_8():
    assert _run("stylesheet_hrefs('guide/index', 'dirhtml', {'html_style': 'site.css'}) == ['../_static/pygments.css', '../_static/site.css']") == 'True'

def test_call_9():
    assert _run("stylesheet_hrefs('index', 'dirhtml', {}, ['basic.css']) == ['_static/pygments.css', '_static/basic.css']") == 'True'

def test_call_10():
    assert _run("stylesheet_hrefs('_static/notes', 'html', {}, []) == ['pygments.css']") == 'True'

def test_call_11():
    assert _run("stylesheet_origins('html', {'html_css_files': ['custom.css']}, ['basic.css', 'alabaster.css'], dark_mode=True) == [('_static/pygments.css', 'highlighting'), ('_static/pygments_dark.css', 'highlighting'), ('_static/basic.css', 'style'), ('_static/alabaster.css', 'style'), ('_static/custom.css', 'user')]") == 'True'

def test_call_12():
    assert _run("stylesheet_origins('html', {'html_style': 'site.css', 'html_css_files': [('extra.css', {'priority': 200})]}) == [('_static/pygments.css', 'highlighting'), ('_static/site.css', 'style'), ('_static/extra.css', 'user')]") == 'True'

def test_call_13():
    assert _run("stylesheet_origins('epub', {'epub_css_files': ['default.css']}) == [('_static/pygments.css', 'highlighting'), ('_static/default.css', 'style'), ('_static/default.css', 'user')]") == 'True'
