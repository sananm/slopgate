from colorsys import rgb_to_hls

import matplotlib as mpl
from matplotlib.figure import Figure

from seaborn._core.typing import default
from seaborn.categorical import _CategoricalPlotter
from seaborn.categorical_colors import palette_line_colors
from seaborn.utils import _default_color


def limiting_hue_level(data, x, y, hue, palette=None, hue_order=None,
                       saturation=0.75, fill=True):
    if hue is None:
        return None
    p = _CategoricalPlotter(data=data, variables=dict(x=x, y=y, hue=hue))
    sat = saturation if fill else 1
    p.map_hue(palette=palette, order=hue_order, saturation=sat)
    table = p._hue_map.lookup_table
    if table is None:
        return None
    gray = p._complement_color("auto", None, p._hue_map)
    best, best_light = None, None
    for level, c in table.items():
        light = rgb_to_hls(*mpl.colors.to_rgb(c))[1]
        if best_light is None or light < best_light:
            best, best_light = level, light
    assert gray is not None and abs(best_light * .6 - gray[0]) < 1e-9
    return best


def edge_gray_bands(palettes, saturation=0.75, width=0.25):
    if width <= 0:
        raise ValueError("width must be positive")
    bands = {}
    for name, gray in palette_line_colors(palettes, saturation=saturation):
        idx = int(gray // width)
        bands.setdefault(idx, []).append(name)
    return [(int(k), list(v)) for k, v in sorted(bands.items())]


def linecolor_basis(data, x, y, hue=None, color=None, linecolor="auto"):
    p = _CategoricalPlotter(
        data=data, variables=dict(x=x, y=y, hue=hue), color=color,
    )
    p.map_hue(palette=None)
    ax = Figure().subplots()
    base = _default_color(ax.fill_between, hue, color, {})
    out = p._complement_color(linecolor, base, p._hue_map)
    automatic = linecolor is None or linecolor is default or (
        isinstance(linecolor, str) and linecolor in ("auto", "gray")
    )
    if not automatic:
        return "explicit"
    if out is None:
        return "none"
    if p._hue_map.lookup_table is not None:
        return "hue"
    if color is not None:
        return "color"
    return "cycle"
