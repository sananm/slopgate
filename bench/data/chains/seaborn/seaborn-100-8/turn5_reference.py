import matplotlib as mpl

from seaborn import rcmod
from seaborn.cycle_probe import styled_context
from seaborn.rcmod import axes_style, plotting_context


def style_diff(style, other, rc=None):
    first = axes_style(style, rc)
    second = axes_style(other)
    if not first:
        raise RuntimeError("style getter returned no parameters")
    rows = []
    for key, value in first.items():
        theirs = second.get(key)
        if value != theirs:
            rows.append((key, value, theirs))
    return rows


def font_sizes(context, font_scale=1, rc=None):
    # the getter only exposes which keys font_scale touches through its output
    plain = plotting_context(context, 1)
    doubled = plotting_context(context, 2)
    font_keys = [key for key in plain if doubled[key] != plain[key]]
    final = plotting_context(context, font_scale, rc)
    if any(key not in final for key in font_keys):
        raise RuntimeError("context getter dropped a font key")
    return [(key, float(round(final[key], 2))) for key in font_keys]


def themed_probe(style, palette, context="notebook", font_scale=1):
    mapping = mpl.colors.colorConverter.colors
    saved = {code: mapping[code] for code in "bgrmyck"}
    size_before = mpl.rcParams["font.size"]
    try:
        with mpl.rc_context():
            rcmod.set(context=context, style=style, palette=palette, font_scale=font_scale)
            themed_size = mpl.rcParams["font.size"]
            face, n, blue = styled_context(style, palette)
            if mpl.rcParams["font.size"] != themed_size:
                raise RuntimeError("style probe leaked context changes")
    finally:
        for code, value in saved.items():
            mapping[code] = value
    if mpl.rcParams["font.size"] != size_before:
        raise RuntimeError("theme was not undone")
    return (face, n, blue, float(round(themed_size, 2)))
