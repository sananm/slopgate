from types import SimpleNamespace

from sphinx.builders.html import (
    StandaloneHTMLBuilder,
    convert_html_css_files,
    convert_html_js_files,
)
from sphinx.builders.html.asset_order import ordered_stylesheets


def builder_stylesheets(html_style, theme_stylesheets, extension_css, user_css, dark_mode=False):
    cfg = SimpleNamespace(html_style=html_style, html_css_files=list(user_css))
    convert_html_css_files(None, cfg)
    cfg.html_css_files = [(f, dict(a)) for f, a in cfg.html_css_files]
    builder = object.__new__(StandaloneHTMLBuilder)
    builder.config = cfg
    if theme_stylesheets is None:
        builder.theme = None
    else:
        builder.theme = SimpleNamespace(stylesheets=tuple(theme_stylesheets))
    builder.dark_highlighter = object() if dark_mode else None
    builder._registry = SimpleNamespace(
        css_files=[(f, dict(a)) for f, a in extension_css])
    StandaloneHTMLBuilder.init_css_files(builder)
    ordered = sorted(builder._css_files, key=lambda css: css.priority)
    return [(str(css.filename), int(css.priority)) for css in ordered]


def builder_scripts(extension_js, user_js, translations=False):
    cfg = SimpleNamespace(html_js_files=list(user_js))
    convert_html_js_files(None, cfg)
    cfg.html_js_files = [(f, dict(a)) for f, a in cfg.html_js_files]
    builder = object.__new__(StandaloneHTMLBuilder)
    builder.config = cfg
    builder._registry = SimpleNamespace(
        js_files=[(f, dict(a)) for f, a in extension_js])
    catalogue = 'sphinx.js' if translations else ''
    builder._get_translations_js = lambda: catalogue
    StandaloneHTMLBuilder.init_js_files(builder)
    ordered = sorted(builder._js_files, key=lambda js: js.priority)
    return [(str(js.filename), int(js.priority)) for js in ordered]


def repeated_stylesheets(theme_css, extension_css, user_css, dark_mode=False):
    seen = {}
    page = ordered_stylesheets(theme_css, extension_css, user_css, dark_mode=dark_mode)
    for filename, priority in page:
        seen.setdefault(filename, []).append(priority)
    result = []
    for filename, priorities in seen.items():
        if len(priorities) > 1:
            result.append((filename, tuple(priorities)))
    return result
