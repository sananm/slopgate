import numpy as np
import pandas as pd
import matplotlib as mpl
import matplotlib.figure
import matplotlib.collections

from seaborn._marks.line import Path, Paths, Range, Dash
from seaborn._core.scales import Continuous
from seaborn._core.properties import Coordinate


def trace_vertices(data, orient="x", sort=True):
    mark = Path() if sort else Paths()
    df = pd.DataFrame(data).copy()
    df = df.mask(df.isin([np.inf, -np.inf]), np.nan)
    if mark._sort:
        df = df.dropna()
    else:
        present = df.notna().all(axis=1)
        df = df.assign(**{a: df[a].where(present) for a in "xy" if a in df})
    out = []
    for seg in mark._setup_segments(df, orient):
        for x, y in np.asarray(seg, dtype=float):
            out.append((
                None if np.isnan(x) else float(x),
                None if np.isnan(y) else float(y),
            ))
    return out


def range_extents(data, orient="x"):
    mark = Range()
    df = pd.DataFrame(data).copy()
    df = df.mask(df.isin([np.inf, -np.inf]), np.nan)
    present = df.notna().all(axis=1)
    df = df.assign(**{a: df[a].where(present) for a in "xy" if a in df})
    ori = ["x", "y"].index(orient)
    out = []
    for seg in mark._setup_segments(df, orient):
        arr = np.asarray(seg, dtype=float)
        if not len(arr):
            continue
        out.append((float(arr[0, ori]), tuple(float(v) for v in arr[:, 1 - ori])))
    return out


def segment_bounds(data, orient="x", mark="path"):
    m = {"path": Path, "paths": Paths, "range": Range, "dash": Dash}[mark]()
    df = pd.DataFrame(data).copy()
    if isinstance(m, Dash):
        width = df["width"] if "width" in df else m.width.default
        pos = df[orient].astype(float).rename(orient)
        spacing = Continuous()._setup(pos, Coordinate(orient))._spacing(pos)
        df["width"] = width * spacing
    df = df.mask(df.isin([np.inf, -np.inf]), np.nan)
    if m._sort:
        df = df.dropna()
    else:
        present = df.notna().all(axis=1)
        df = df.assign(**{a: df[a].where(present) for a in "xy" if a in df})
    segments = []
    segments.extend(m._setup_segments(df, orient))
    fig = mpl.figure.Figure()
    ax = fig.add_subplot()
    lines = mpl.collections.LineCollection(segments)
    ax.add_collection(lines, autolim=False)
    if segments:
        ax.update_datalim(np.concatenate(segments))
    ext = np.asarray(ax.dataLim.extents, dtype=float)
    if not np.isfinite(ext).all():
        return None
    return tuple(round(float(v), 6) for v in ext)
