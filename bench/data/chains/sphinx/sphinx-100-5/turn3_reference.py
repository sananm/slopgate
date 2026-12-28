import html
import os
from types import SimpleNamespace

from sphinx.builders.html import StandaloneHTMLBuilder, convert_html_css_files
from sphinx.builders.html.builder_asset_probe import builder_stylesheets


def primary_stylesheets(html_style, theme_stylesheets):
    builder = object.__new__(StandaloneHTMLBuilder)
    builder.config = SimpleNamespace(html_style=html_style)
    if theme_stylesheets is None:
        builder.theme = None
    else:
        builder.theme = SimpleNamespace(stylesheets=tuple(theme_stylesheets))
    builder._css_files = []
    for filename in StandaloneHTMLBuilder._get_style_filenames(builder):
        StandaloneHTMLBuilder.add_css_file(builder, filename, priority=200)
    return [os.fspath(css.filename) for css in builder._css_files]


def stylesheet_link_tags(html_style, theme_stylesheets, extension_css, user_css, dark_mode=False):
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
    tags = []
    for css in sorted(builder._css_files, key=lambda c: c.priority):
        attrs = [
            f'{key}="{html.escape(str(value), quote=True)}"'
            for key, value in css.attributes.items()
            if value is not None
        ]
        tags.append(f'<link {" ".join(sorted(attrs))} href="{os.fspath(css.filename)}" />')
    return tags


def priority_bands(html_style, theme_stylesheets, extension_css, user_css, dark_mode=False):
    page = builder_stylesheets(html_style, theme_stylesheets, extension_css,
                               user_css, dark_mode=dark_mode)
    bands = []
    for filename, priority in page:
        if bands and bands[-1][0] == priority:
            bands[-1][1].append(filename)
        else:
            bands.append((priority, [filename]))
    return [(priority, tuple(names)) for priority, names in bands]
