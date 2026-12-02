from colorsys import rgb_to_hls

import matplotlib as mpl

from seaborn.categorical import _CategoricalPlotter
from seaborn.categorical_contrast import fill_edge_contrast
from seaborn.categorical_edges import limiting_hue_level


def low_contrast_fills(data, x, y, hue=None, palette=None, color=None,
                       saturation=0.75, fill=True, threshold=0.15):
    if threshold <= 0:
        raise ValueError("threshold must be positive")
    rows = fill_edge_contrast(
        data, x, y, hue=hue, palette=palette, color=color,
        saturation=saturation, fill=fill,
    )
    flagged = [(key, contrast) for key, _, contrast in rows if contrast < threshold]
    flagged.sort(key=lambda r: r[1])
    return flagged


def readability_summary(data, x, y, hue, palette=None, hue_order=None,
                        saturation=0.75, fill=True, threshold=0.15):
    if threshold <= 0:
        raise ValueError("threshold must be positive")
    if hue is None:
        return None
    limiting = limiting_hue_level(
        data, x, y, hue, palette=palette, hue_order=hue_order,
        saturation=saturation, fill=fill,
    )
    if limiting is None:
        return None
    p = _CategoricalPlotter(data=data, variables=dict(x=x, y=y, hue=hue))
    p.map_hue(palette=palette, order=hue_order,
              saturation=saturation if fill else 1)
    gray = float(p._complement_color("auto", None, p._hue_map)[0])
    flagged = []
    for level, c in p._hue_map.lookup_table.items():
        light = rgb_to_hls(*mpl.colors.to_rgb(c))[1]
        if round(light - gray, 4) < threshold:
            flagged.append(level)
    return {"gray": round(gray, 4) + 0.0, "limiting": limiting, "flagged": flagged}


def rank_palette_readability(palettes, saturation=0.75):
    scored = []
    for name, colors in palettes.items():
        colors = list(colors)
        if not colors:
            continue
        levels = [f"L{i}" for i in range(len(colors))]
        data = {"cat": levels, "val": list(range(len(levels))), "h": levels}
        p = _CategoricalPlotter(data=data, variables=dict(x="cat", y="val", hue="h"))
        p.map_hue(palette=colors, order=levels, saturation=saturation)
        gray = float(p._complement_color("auto", None, p._hue_map)[0])
        worst = min(
            rgb_to_hls(*mpl.colors.to_rgb(c))[1] - gray
            for c in p._hue_map.lookup_table.values()
        )
        scored.append((name, round(float(worst), 4) + 0.0))
    scored.sort(key=lambda r: (-r[1], r[0]))
    return scored
