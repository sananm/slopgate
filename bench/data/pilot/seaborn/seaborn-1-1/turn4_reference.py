from colorsys import rgb_to_hls

import matplotlib as mpl
from matplotlib.figure import Figure

from seaborn.categorical import _CategoricalPlotter
from seaborn.categorical_colors import resolve_line_color
from seaborn.categorical_edges import limiting_hue_level
from seaborn.categorical_outline import explain_linecolor
from seaborn.utils import _default_color


def fill_edge_contrast(data, x, y, hue=None, palette=None, color=None,
                       saturation=0.75, fill=True):
    line = resolve_line_color(
        data, x, y, hue=hue, palette=palette, color=color,
        saturation=saturation, fill=fill, linecolor="auto",
    )
    if line is None:
        return []
    gray = float(line[0])
    sat = saturation if fill else 1
    if hue is None:
        ax = Figure().subplots()
        base = _default_color(ax.fill_between, None, color, {}, saturation=sat)
        fills = [(None, base)]
    else:
        p = _CategoricalPlotter(data=data, variables=dict(x=x, y=y, hue=hue))
        p.map_hue(palette=palette, saturation=sat)
        table = p._hue_map.lookup_table
        fills = list(table.items()) if table is not None else []
    out = []
    for key, c in fills:
        light = float(rgb_to_hls(*mpl.colors.to_rgb(c))[1])
        out.append((key, round(light, 4) + 0.0, round(light - gray, 4) + 0.0))
    return out


def group_linecolor_specs(data, x, y, specs):
    groups = {}
    for i, spec in enumerate(specs):
        bad = {"data", "x", "y"} & set(spec)
        if bad:
            raise ValueError(f"spec {i} may not set {sorted(bad)}")
        source, _, _ = explain_linecolor(data, x, y, **spec)
        groups.setdefault(source, []).append(i)
    return {k: sorted(groups[k]) for k in sorted(groups)}


def outline_succession(data, x, y, hue, palette=None, hue_order=None,
                       saturation=0.75, fill=True):
    if hue is None:
        return []
    p = _CategoricalPlotter(data=data, variables=dict(x=x, y=y, hue=hue))
    p.map_hue(palette=palette, order=hue_order,
              saturation=saturation if fill else 1)
    table = p._hue_map.lookup_table
    if table is None:
        return []
    remaining = {k: mpl.colors.to_rgb(v) for k, v in table.items()}
    out = []
    while remaining:
        levels = list(remaining)
        sub = {"c": list(range(len(levels))), "v": list(range(len(levels))),
               "h": levels}
        level = limiting_hue_level(
            sub, "c", "v", "h", palette=dict(remaining), hue_order=levels,
            saturation=1, fill=True,
        )
        light = rgb_to_hls(*remaining[level])[1]
        out.append((level, round(float(.6 * light), 4) + 0.0))
        del remaining[level]
    return out
