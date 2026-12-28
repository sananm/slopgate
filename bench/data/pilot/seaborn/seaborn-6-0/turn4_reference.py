import numpy as np
import pandas as pd
import matplotlib as mpl
import matplotlib.figure

from seaborn._marks.base import resolve_properties, resolve_color
from seaborn._marks.text import Text
from seaborn._marks.line import Paths
from seaborn._marks.area import Area, Band
from seaborn._marks.label_geometry import text_placements


def text_label_styles(data, halign=None, valign=None, offset=None, color=None, fontsize=None):
    kws = dict(halign=halign, valign=valign, offset=offset, color=color, fontsize=fontsize)
    mark = Text(**{k: v for k, v in kws.items() if v is not None})
    vals = resolve_properties(mark, {}, {})
    rgba = tuple(round(float(c), 6) + 0.0 for c in resolve_color(mark, {}, "", {}))
    size = round(float(vals["fontsize"]), 6) + 0.0
    out = []
    for _x, _y, text, ha, va, dx, dy in text_placements(data, halign, valign, offset):
        out.append((text, ha, va, dx, dy, rgba, size))
    return out


def path_stroke_styles(groups, **props):
    mark = Paths(**props)
    frames = [(dict(k), pd.DataFrame(d).copy()) for k, d in groups]
    fig = mpl.figure.Figure()
    ax = fig.add_subplot()

    def split_gen(keep_na=False):
        for keys, f in frames:
            df = f.mask(f.isin([np.inf, -np.inf]), np.nan)
            if keep_na:
                present = df.notna().all(axis=1)
                df = df.assign(**{a: df[a].where(present) for a in "xy"})
            else:
                df = df.dropna()
            yield keys, df, ax

    mark._plot(split_gen, {}, "x")
    if not ax.collections:
        return []
    coll = ax.collections[0]
    colors = np.asarray(coll.get_colors(), dtype=float)
    lws = np.asarray(coll.get_linewidths(), dtype=float)
    out = []
    for i, path in enumerate(coll.get_paths()):
        rgba = tuple(round(float(c), 6) + 0.0 for c in colors[i % len(colors)])
        lw = round(float(lws[i % len(lws)]), 6) + 0.0
        out.append((rgba, lw, int(len(path.vertices))))
    return out


def fill_patch_styles(groups, mark="band", orient="x"):
    m = {"band": Band, "area": Area}[mark]()
    frames = []
    for keys, d in groups:
        df = pd.DataFrame(d).copy()
        df = df.mask(df.isin([np.inf, -np.inf]), np.nan).dropna()
        if df.empty:
            continue
        if isinstance(m, Area) and "baseline" not in df:
            df["baseline"] = resolve_properties(m, df, {})["baseline"]
        frames.append((dict(keys), df))
    fig = mpl.figure.Figure()
    ax = fig.add_subplot()

    def split_gen(keep_na=False):
        for keys, df in frames:
            yield keys, df, ax

    m._plot(split_gen, {}, orient)
    out = []
    for patch in ax.patches:
        fc = tuple(round(float(c), 6) + 0.0 for c in patch.get_facecolor())
        ec = tuple(round(float(c), 6) + 0.0 for c in patch.get_edgecolor())
        lw = round(float(patch.get_linewidth()), 6) + 0.0
        out.append((fc, ec, lw, int(len(patch.get_xy()))))
    return out
