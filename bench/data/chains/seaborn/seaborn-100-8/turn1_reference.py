import re

import numpy as np

from seaborn.palettes import MPL_QUAL_PALS, color_palette, mpl_palette


def sample_positions(name, n_colors=6):
    n_colors = int(n_colors)
    if n_colors < 1:
        return []
    if name in MPL_QUAL_PALS:
        # qualitative maps are indexed at their exact stops, possibly fewer than asked
        bins = np.linspace(0, 1, MPL_QUAL_PALS[name])[:n_colors]
    else:
        # continuous maps (and "_d" blends) skip both extremes
        bins = np.linspace(0, 1, n_colors + 2)[1:-1]
    drawn = mpl_palette(name, n_colors)
    if len(drawn) != len(bins):
        raise RuntimeError("sample count disagrees with mpl_palette")
    return [round(float(b), 4) for b in bins]


def swatch_layout(palette, n_colors=None):
    pal = color_palette(palette, n_colors)
    html = pal._repr_html_()
    rects = re.findall(r'<rect x="(\d+)"[^>]*?fill:(#[0-9a-fA-F]{6});', html)
    layout = [(int(x), c.lower()) for x, c in rects]
    expected = list(pal.as_hex())
    if [c for _, c in layout] != expected:
        raise RuntimeError("rich display disagrees with as_hex")
    return sorted(layout, key=lambda item: item[0])


def palette_from_swatches(html):
    rects = re.findall(r'<rect x="(\d+)"[^>]*?fill:#([0-9a-fA-F]{6});', html)
    swatches = []
    for x, hexcode in rects:
        rgb = tuple(int(hexcode[i:i + 2], 16) for i in (0, 2, 4))
        swatches.append((int(x), rgb))
    swatches.sort(key=lambda item: item[0])
    return [rgb for _, rgb in swatches]
