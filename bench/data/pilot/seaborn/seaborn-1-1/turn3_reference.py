from colorsys import rgb_to_hls

import matplotlib as mpl

from seaborn._core.typing import default
from seaborn.categorical import _CategoricalPlotter
from seaborn.categorical_colors import palette_line_colors, resolve_line_color
from seaborn.categorical_edges import limiting_hue_level


def explain_linecolor(data, x, y, hue=None, palette=None, color=None,
                      saturation=0.75, fill=True, linecolor="auto"):
    automatic = linecolor is None or linecolor is default or (
        isinstance(linecolor, str) and linecolor in ("auto", "gray")
    )
    out = resolve_line_color(
        data, x, y, hue=hue, palette=palette, color=color,
        saturation=saturation, fill=fill, linecolor=linecolor,
    )
    if not automatic:
        return ("explicit", None, None)
    if out is None:
        return ("none", None, None)
    gray = round(float(out[0]), 4) + 0.0
    if hue is not None:
        level = limiting_hue_level(
            data, x, y, hue, palette=palette,
            saturation=saturation, fill=fill,
        )
        return ("hue", gray, level)
    if color is not None:
        return ("color", gray, None)
    return ("cycle", gray, None)


def rank_palette_edges(palettes, saturation=0.75):
    ranked = palette_line_colors(palettes, saturation=saturation)
    out = []
    for name, gray in ranked:
        colors = list(palettes[name])
        levels = [f"L{i}" for i in range(len(colors))]
        data = {"cat": levels, "val": list(range(len(levels))), "h": levels}
        level = limiting_hue_level(
            data, "cat", "val", "h", palette=colors, hue_order=levels,
            saturation=saturation, fill=True,
        )
        out.append((name, round(float(gray), 4) + 0.0, levels.index(level)))
    return out


def lightness_margins(data, x, y, hue, palette=None, hue_order=None,
                      saturation=0.75, fill=True):
    if hue is None:
        return []
    limiting = limiting_hue_level(
        data, x, y, hue, palette=palette, hue_order=hue_order,
        saturation=saturation, fill=fill,
    )
    if limiting is None:
        return []
    p = _CategoricalPlotter(data=data, variables=dict(x=x, y=y, hue=hue))
    p.map_hue(palette=palette, order=hue_order,
              saturation=saturation if fill else 1)
    gray = float(p._complement_color("auto", None, p._hue_map)[0])
    out = []
    for level, c in p._hue_map.lookup_table.items():
        light = rgb_to_hls(*mpl.colors.to_rgb(c))[1]
        margin = max(0.0, round(.6 * light - gray, 4))
        out.append((level, margin + 0.0))
    return out
