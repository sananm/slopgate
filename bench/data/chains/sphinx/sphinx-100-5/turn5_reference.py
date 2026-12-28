import os
from types import SimpleNamespace

from sphinx.builders import Builder
from sphinx.builders.dirhtml import DirectoryHTMLBuilder
from sphinx.builders.html import StandaloneHTMLBuilder, convert_html_js_files
from sphinx.builders.html.builder_page_styles import page_stylesheets


def highlight_styles(pygments_style, theme_settings=None):
    builder = object.__new__(StandaloneHTMLBuilder)
    builder.config = SimpleNamespace(pygments_style=pygments_style)
    if theme_settings is None:
        builder.theme = None
    else:
        builder.theme = SimpleNamespace(
            pygments_style_default=theme_settings.get('pygments_style_default'),
            pygments_style_dark=theme_settings.get('pygments_style_dark'),
        )
    StandaloneHTMLBuilder.init_highlighter(builder)
    light = builder.highlighter.formatter_args['style'].__name__
    if builder.dark_highlighter is None:
        return (light, None)
    return (light, builder.dark_highlighter.formatter_args['style'].__name__)


def themed_stylesheets(builder_name, config_values, theme_settings=None):
    builder = object.__new__(StandaloneHTMLBuilder)
    builder.config = SimpleNamespace(pygments_style=config_values.get('pygments_style'))
    stylesheets = None
    builder.theme = None
    if theme_settings is not None:
        stylesheets = list(theme_settings.get('stylesheets', ()))
        builder.theme = SimpleNamespace(
            pygments_style_default=theme_settings.get('pygments_style_default'),
            pygments_style_dark=theme_settings.get('pygments_style_dark'),
        )
    StandaloneHTMLBuilder.init_highlighter(builder)
    dark = builder.dark_highlighter is not None
    return page_stylesheets(builder_name, config_values, stylesheets, dark_mode=dark)


def page_scripts(builder_name, config_values, translations=False):
    cls = DirectoryHTMLBuilder if builder_name == 'dirhtml' else StandaloneHTMLBuilder
    builder = object.__new__(cls)
    builder.name = builder_name
    cfg = SimpleNamespace(html_js_files=[])
    for key, value in config_values.items():
        setattr(cfg, key, value)
    builder.config = cfg
    selected = Builder.get_builder_config(builder, 'js_files', 'html')
    raw = SimpleNamespace(html_js_files=list(selected))
    convert_html_js_files(None, raw)
    normalised = [(f, dict(a)) for f, a in raw.html_js_files]
    for option in (f'{builder_name}_js_files', 'html_js_files'):
        if hasattr(cfg, option):
            setattr(cfg, option, normalised)
            break
    builder._registry = SimpleNamespace(js_files=[])
    catalogue = 'sphinx.js' if translations else ''
    builder._get_translations_js = lambda: catalogue
    StandaloneHTMLBuilder.init_js_files(builder)
    ordered = sorted(builder._js_files, key=lambda js: js.priority)
    return [(os.fspath(js.filename), int(js.priority)) for js in ordered]
