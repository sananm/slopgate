import os
from types import SimpleNamespace

from sphinx.builders import Builder
from sphinx.builders.dirhtml import DirectoryHTMLBuilder
from sphinx.builders.html import StandaloneHTMLBuilder, convert_html_css_files
from sphinx.builders.html.stylesheet_preview import primary_stylesheets
from sphinx.util.osutil import relative_uri


def page_stylesheets(builder_name, config_values, theme_stylesheets=None, dark_mode=False):
    cls = DirectoryHTMLBuilder if builder_name == 'dirhtml' else StandaloneHTMLBuilder
    builder = object.__new__(cls)
    builder.name = builder_name
    cfg = SimpleNamespace(html_style=None, html_css_files=[])
    for key, value in config_values.items():
        setattr(cfg, key, value)
    builder.config = cfg
    selected = Builder.get_builder_config(builder, 'css_files', 'html')
    raw = SimpleNamespace(html_css_files=list(selected))
    convert_html_css_files(None, raw)
    normalised = [(f, dict(a)) for f, a in raw.html_css_files]
    for option in (f'{builder_name}_css_files', 'html_css_files'):
        if hasattr(cfg, option):
            setattr(cfg, option, normalised)
            break
    if theme_stylesheets is None:
        builder.theme = None
    else:
        builder.theme = SimpleNamespace(stylesheets=tuple(theme_stylesheets))
    builder.dark_highlighter = object() if dark_mode else None
    builder._registry = SimpleNamespace(css_files=[])
    StandaloneHTMLBuilder.init_css_files(builder)
    ordered = sorted(builder._css_files, key=lambda css: css.priority)
    return [(os.fspath(css.filename), int(css.priority)) for css in ordered]


def stylesheet_hrefs(pagename, builder_name, config_values, theme_stylesheets=None, dark_mode=False):
    if builder_name == 'dirhtml':
        builder = object.__new__(DirectoryHTMLBuilder)
        baseuri = DirectoryHTMLBuilder.get_target_uri(builder, pagename)
    else:
        builder = object.__new__(StandaloneHTMLBuilder)
        builder.link_suffix = '.html'
        baseuri = StandaloneHTMLBuilder.get_target_uri(builder, pagename)
    baseuri = baseuri.rsplit('#', 1)[0]
    hrefs = []
    page = page_stylesheets(builder_name, config_values, theme_stylesheets, dark_mode)
    for filename, _priority in page:
        if '://' in filename:
            hrefs.append(filename)
            continue
        uri = relative_uri(baseuri, filename) or '#'
        if uri == '#' and not builder.allow_sharp_as_current_path:
            uri = baseuri
        hrefs.append(uri)
    return hrefs


def stylesheet_origins(builder_name, config_values, theme_stylesheets=None, dark_mode=False):
    primary = set(primary_stylesheets(config_values.get('html_style'), theme_stylesheets))
    highlighting = {'_static/pygments.css', '_static/pygments_dark.css'}
    result = []
    page = page_stylesheets(builder_name, config_values, theme_stylesheets, dark_mode)
    for filename, priority in page:
        if priority == 200 and filename in highlighting:
            origin = 'highlighting'
        elif priority == 200 and filename in primary:
            origin = 'style'
        else:
            origin = 'user'
        result.append((filename, origin))
    return result
