import numpy as np
import pandas as pd
import matplotlib as mpl
import matplotlib.figure
import matplotlib.collections

from seaborn._marks.line import Paths, Dash
from seaborn._marks.segment_geometry import range_extents
from seaborn._core.scales import Continuous
from seaborn._core.properties import Coordinate


def dash_spans(data, orient="x"):
    mark = Dash()
    df = pd.DataFrame(data).copy()
    pos = df[orient].astype(float).rename(orient)
    spacing = Continuous()._setup(pos, Coordinate(orient))._spacing(pos)
    width = df["width"] if "width" in df else mark.width.default
    df["width"] = width * spacing
    df = df.mask(df.isin([np.inf, -np.inf]), np.nan)
    present = df.notna().all(axis=1)
    df = df.assign(**{a: df[a].where(present) for a in "xy"})
    out = []
    for seg in mark._setup_segments(df, orient):
        out.append(tuple(
            tuple(None if np.isnan(v) else round(float(v), 6) for v in pt)
            for pt in seg
        ))
    return out


def range_caps(data, orient="x", width=None):
    mark = Dash()
    spans = range_extents(data, orient)
    if not spans:
        return []
    ori = ["x", "y"].index(orient)
    val = "xy"[1 - ori]
    rows = []
    for pos, values in spans:
        rows.append({orient: pos, val: values[0]})
        rows.append({orient: pos, val: values[-1]})
    df = pd.DataFrame(rows)[["x", "y"]].astype(float)
    rel = mark.width.default if width is None else width
    pos = df[orient].rename(orient)
    spacing = Continuous()._setup(pos, Coordinate(orient))._spacing(pos)
    df["width"] = rel * spacing
    out = []
    for seg in mark._setup_segments(df, orient):
        out.append(tuple(tuple(round(float(v), 6) for v in pt) for pt in seg))
    return out


def collection_extent(groups, orient="x", mark="paths"):
    m = {"paths": Paths, "dash": Dash}[mark]()
    frames = [pd.DataFrame(g).copy() for g in groups]
    if isinstance(m, Dash) and frames:
        pos = pd.concat([f[orient] for f in frames], ignore_index=True)
        pos = pos.astype(float).rename(orient)
        spacing = Continuous()._setup(pos, Coordinate(orient))._spacing(pos)
        for f in frames:
            w = f["width"] if "width" in f else m.width.default
            f["width"] = w * spacing
    fig = mpl.figure.Figure()
    ax = fig.add_subplot()

    def split_gen(keep_na=False):
        for f in frames:
            df = f.mask(f.isin([np.inf, -np.inf]), np.nan)
            if keep_na:
                present = df.notna().all(axis=1)
                df = df.assign(**{a: df[a].where(present) for a in "xy" if a in df})
            else:
                df = df.dropna()
            yield {}, df, ax

    m._plot(split_gen, {}, orient)
    if not ax.collections:
        return (0, None, None)
    lines = ax.collections[0]
    count = len(lines.get_paths())
    ext = np.asarray(ax.dataLim.extents, dtype=float)
    bounds = tuple(round(float(v), 6) for v in ext) if np.isfinite(ext).all() else None
    return (count, lines.get_capstyle(), bounds)
