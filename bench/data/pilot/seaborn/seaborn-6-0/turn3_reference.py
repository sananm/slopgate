import numpy as np
import pandas as pd
import matplotlib as mpl
import matplotlib.figure
import matplotlib.text

from seaborn._marks.text import Text
from seaborn._marks.line import Path, Line, Paths, Lines
from seaborn._marks.cap_geometry import dash_spans


def text_placements(data, halign=None, valign=None, offset=None):
    kws = {k: v for k, v in dict(halign=halign, valign=valign, offset=offset).items()
           if v is not None}
    mark = Text(**kws)
    df = pd.DataFrame(data).copy()
    df = df.mask(df.isin([np.inf, -np.inf]), np.nan)
    fig = mpl.figure.Figure()
    ax = fig.add_subplot()

    def split_gen(keep_na=False):
        if keep_na:
            present = df.notna().all(axis=1)
            yield {}, df.assign(**{a: df[a].where(present) for a in "xy"}), ax
        else:
            yield {}, df.dropna(), ax

    mark._plot(split_gen, {}, "x")
    out = []
    for art in ax.texts:
        x, y = art.get_position()
        disp = np.asarray(art.get_transform().transform([x, y]), dtype=float)
        base = np.asarray(ax.transData.transform([x, y]), dtype=float)
        dx, dy = (disp - base) * 72 / fig.dpi
        out.append((
            float(x), float(y), art.get_text(),
            art.get_horizontalalignment(), art.get_verticalalignment(),
            round(float(dx), 6) + 0.0, round(float(dy), 6) + 0.0,
        ))
    return out


def dash_value_labels(data, orient="x"):
    ori = ["x", "y"].index(orient)
    val = 1 - ori
    rows = []
    for _start, end in dash_spans(data, orient):
        if None in end:
            continue
        rows.append({"x": end[0], "y": end[1], "text": end[val]})
    if not rows:
        return []
    df = pd.DataFrame(rows)
    mark = Text(halign="left") if orient == "x" else Text(valign="bottom")
    fig = mpl.figure.Figure()
    ax = fig.add_subplot()

    def split_gen(keep_na=False):
        yield {}, df, ax

    mark._plot(split_gen, {}, orient)
    out = []
    for art in ax.texts:
        x, y = art.get_position()
        disp = np.asarray(art.get_transform().transform([x, y]), dtype=float)
        base = np.asarray(ax.transData.transform([x, y]), dtype=float)
        dx, dy = (disp - base) * 72 / fig.dpi
        out.append((float(x), float(y), art.get_text(),
                    round(float(dx), 6) + 0.0, round(float(dy), 6) + 0.0))
    return out


def stroke_widths(groups, mark="path", orient="x"):
    m = {"path": Path, "line": Line, "paths": Paths, "lines": Lines}[mark]()
    frames = [(dict(k), pd.DataFrame(d).copy()) for k, d in groups]
    fig = mpl.figure.Figure()
    ax = fig.add_subplot()

    def split_gen(keep_na=False):
        for keys, f in frames:
            df = f.mask(f.isin([np.inf, -np.inf]), np.nan)
            if keep_na:
                present = df.notna().all(axis=1)
                df = df.assign(**{a: df[a].where(present) for a in "xy" if a in df})
            else:
                df = df.dropna()
            yield keys, df, ax

    m._plot(split_gen, {}, orient)
    if isinstance(m, Paths):
        if not ax.collections:
            return []
        coll = ax.collections[0]
        lws = list(coll.get_linewidths())
        verts = [np.asarray(p.vertices, dtype=float) for p in coll.get_paths()]
    else:
        lws = [line.get_linewidth() for line in ax.lines]
        verts = [np.column_stack([np.asarray(line.get_xdata(), dtype=float),
                                  np.asarray(line.get_ydata(), dtype=float)])
                 for line in ax.lines]
    out = []
    for lw, xy in zip(lws, verts):
        xy = xy.reshape(-1, 2)
        first = None
        if len(xy):
            first = tuple(None if np.isnan(v) else float(v) for v in xy[0])
        out.append((round(float(lw), 6), int(len(xy)), first))
    return out
