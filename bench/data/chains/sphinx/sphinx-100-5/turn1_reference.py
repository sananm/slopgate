import html
import posixpath
from types import SimpleNamespace

from sphinx.builders.html import convert_html_css_files, convert_html_js_files
from sphinx.builders.html._assets import _CascadingStyleSheet, _JavaScript


def ordered_script_paths(extension_js, user_js, translations=False):
    assets = []

    def add_js(filename, **kwargs):
        if filename and '://' not in filename:
            filename = posixpath.join('_static', filename)
        asset = _JavaScript(filename, **kwargs)
        if asset not in assets:
            assets.append(asset)

    for name in ('documentation_options.js', 'doctools.js', 'sphinx_highlight.js'):
        add_js(name, priority=200)
    for filename, attrs in extension_js:
        add_js(filename or '', **dict(attrs))
    cfg = SimpleNamespace(html_js_files=list(user_js))
    convert_html_js_files(None, cfg)
    for filename, attrs in cfg.html_js_files:
        attrs = dict(attrs)
        attrs.setdefault('priority', 800)
        add_js(filename or '', **attrs)
    if translations:
        add_js('translations.js')
    ordered = sorted(assets, key=lambda js: js.priority)
    return [str(js.filename) for js in ordered]


def ordered_stylesheets(theme_css, extension_css, user_css, dark_mode=False):
    assets = []

    def add_css(filename, **kwargs):
        if '://' not in filename:
            filename = posixpath.join('_static', filename)
        asset = _CascadingStyleSheet(filename, **kwargs)
        if asset not in assets:
            assets.append(asset)

    add_css('pygments.css', priority=200)
    if dark_mode:
        add_css('pygments_dark.css', priority=200,
                media='(prefers-color-scheme: dark)', id='pygments_dark_css')
    for filename in theme_css:
        add_css(filename, priority=200)
    for filename, attrs in extension_css:
        add_css(filename, **dict(attrs))
    cfg = SimpleNamespace(html_css_files=list(user_css))
    convert_html_css_files(None, cfg)
    for filename, attrs in cfg.html_css_files:
        attrs = dict(attrs)
        attrs.setdefault('priority', 800)
        add_css(filename, **attrs)
    ordered = sorted(assets, key=lambda css: css.priority)
    return [(str(css.filename), int(css.priority)) for css in ordered]


def stylesheet_attributes(filename, attrs):
    asset = _CascadingStyleSheet(filename, **dict(attrs))
    parts = []
    for key, value in asset.attributes.items():
        if value is None:
            continue
        parts.append(f'{key}="{html.escape(str(value), quote=True)}"')
    if not parts:
        return ''
    return ' '.join(sorted(parts))
