import re

from seaborn.palettes import color_palette, light_palette
from seaborn.swatch_tools import swatch_layout


def strip_size(palette, n_colors=None):
    pal = color_palette(palette, n_colors)
    html = pal._repr_html_()
    match = re.search(r'<svg\s+width="(\d+)"\s+height="(\d+)"', html)
    if match is None:
        raise RuntimeError("rich display produced no svg header")
    width, height = int(match.group(1)), int(match.group(2))
    rect_widths = [int(w) for w in re.findall(r'<rect [^>]*?width="(\d+)"', html)]
    if sum(rect_widths) != width or len(rect_widths) != len(pal):
        raise RuntimeError("svg width disagrees with drawn swatches")
    return (width, height)


def swatch_at(palette, x, n_colors=None):
    pal = color_palette(palette, n_colors)
    html = pal._repr_html_()
    widths = [int(w) for w in re.findall(r'<rect [^>]*?width="(\d+)"', html)]
    layout = swatch_layout(palette, n_colors)
    if len(widths) != len(layout):
        raise RuntimeError("layout disagrees with rich display")
    for (left, hexcode), width in zip(layout, widths):
        if left <= x < left + width:
            return hexcode
    return None


def anchor_offset(color, n_colors=6, reverse=False):
    ramp = light_palette(color, n_colors, reverse=reverse)
    target = color_palette([color]).as_hex()[0].lower()
    layout = swatch_layout(ramp)
    if len(layout) != len(ramp.as_hex()):
        raise RuntimeError("layout lost swatches")
    for left, hexcode in layout:
        if hexcode == target:
            return left
    return None
