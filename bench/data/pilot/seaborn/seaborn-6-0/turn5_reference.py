import numpy as np
import pandas as pd
import matplotlib as mpl
import matplotlib.figure

from seaborn._marks.area import Area, Band
from seaborn._marks.base import resolve_properties
from seaborn._marks.style_resolution import fill_patch_styles


def band_outline(data, orient="x"):
    mark = Band()
    df = pd.DataFrame(data).copy()
    df = df.mask(df.isin([np.inf, -np.inf]), np.nan).dropna()
    if df.empty:
        return []
    df = mark._standardize_coordinate_parameters(df, orient)
    verts = mark._get_verts(df, orient)
    out = []
    for x, y in np.asarray(verts, dtype=float):
        out.append((round(float(x), 6) + 0.0, round(float(y), 6) + 0.0))
    return out


def area_outline(data, orient="x", baseline=None):
    mark = Area() if baseline is None else Area(baseline=baseline)
    df = pd.DataFrame(data).copy()
    df = df.mask(df.isin([np.inf, -np.inf]), np.nan).dropna()
    if df.empty:
        return []
    df["baseline"] = resolve_properties(mark, df, {})["baseline"]
    df = mark._standardize_coordinate_parameters(df, orient)
    verts = mark._get_verts(df, orient)
    out = []
    for x, y in np.asarray(verts, dtype=float):
        out.append((round(float(x), 6) + 0.0, round(float(y), 6) + 0.0))
    return out


def fill_sticky_edges(groups, mark="area", orient="x"):
    groups = [(dict(k), d) for k, d in groups]
    styles = fill_patch_styles(groups, mark, orient)
    m = {"band": Band, "area": Area}[mark]()
    frames = []
    for keys, d in groups:
        df = pd.DataFrame(d).copy()
        df = df.mask(df.isin([np.inf, -np.inf]), np.nan).dropna()
        if df.empty:
            continue
        if isinstance(m, Area) and "baseline" not in df:
            df["baseline"] = resolve_properties(m, df, {})["baseline"]
        frames.append((keys, df))
    fig = mpl.figure.Figure()
    ax = fig.add_subplot()

    def split_gen(keep_na=False):
        for keys, df in frames:
            yield keys, df, ax

    m._plot(split_gen, {}, orient)
    out = []
    for (fc, _ec, lw, _n), patch in zip(styles, ax.patches):
        sx = tuple(None if np.isinf(v) else float(v) + 0.0 for v in patch.sticky_edges.x)
        sy = tuple(None if np.isinf(v) else float(v) + 0.0 for v in patch.sticky_edges.y)
        out.append((fc, lw, sx, sy))
    return out
