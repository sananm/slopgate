import warnings
import pandas as pd
import matplotlib as mpl
from matplotlib.figure import Figure

from seaborn.categorical import _CategoricalPlotter
from seaborn.utils import _default_color


def resolve_line_color(data, x, y, hue=None, palette=None, color=None,
                       saturation=0.75, fill=True, linecolor="auto"):
    p = _CategoricalPlotter(
        data=data, variables=dict(x=x, y=y, hue=hue), color=color,
    )
    ax = Figure().subplots()
    sat = saturation if fill else 1
    p.map_hue(palette=palette, saturation=sat)
    base = _default_color(ax.fill_between, hue, color, {}, saturation=sat)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", FutureWarning) if False else None
        out = p._complement_color(linecolor, base, p._hue_map)
    if isinstance(out, tuple) and len(out) == 3 and linecolor in (None, "auto", "gray"):
        return tuple(float(v) for v in out)
    return out


def palette_line_colors(palettes, saturation=0.75):
    records = []
    for name, colors in palettes.items():
        levels = [f"L{i}" for i in range(len(colors))]
        df = pd.DataFrame({"cat": levels, "val": list(range(len(levels))), "h": levels})
        p = _CategoricalPlotter(data=df, variables=dict(x="cat", y="val", hue="h"))
        p.map_hue(palette=list(colors), order=levels, saturation=saturation)
        lc = p._complement_color("auto", None, p._hue_map)
        records.append((name, float(lc[0])))
    records.sort(key=lambda r: (r[1], r[0]))
    return records


def saturation_sweep(color, saturations, fill=True):
    df = pd.DataFrame({"cat": ["a", "b"], "val": [1, 2]})
    p = _CategoricalPlotter(data=df, variables=dict(x="cat", y="val", hue=None), color=color)
    p.map_hue(palette=None)
    ax = Figure().subplots()
    out = []
    for s in saturations:
        sat = s if fill else 1
        fc = _default_color(ax.fill_between, None, color, {}, saturation=sat)
        rgb = tuple(float(v) for v in mpl.colors.to_rgb(fc))
        lc = p._complement_color("auto", fc, p._hue_map)
        out.append((s, rgb, float(lc[0])))
    return out
