import itertools
import numpy as np
import pandas as pd
from seaborn._core.facet_rows import undrawn_rows
from seaborn._core.plot import Plotter
from seaborn._core.rules import categorical_order
from seaborn.utils import _version_predates


def subplot_dropped_rows(data):
    frame = pd.DataFrame(data)
    levels = {d: categorical_order(frame[d]) if d in frame else [None] for d in ("col", "row")}
    plotter = Plotter(pyplot=False, theme={})
    _, dropped = undrawn_rows(data)
    out = []
    for r, c in itertools.product(levels["row"], levels["col"]):
        view = {"col": c, "row": r, "ax": None}
        members = set(plotter._filter_subplot_data(frame, view).index)
        key = tuple(v.item() if hasattr(v, "item") else v for v in (c, r))
        out.append((key, [i for i in dropped if i in members]))
    return out


def level_row_counts(data, column):
    frame = pd.DataFrame(data)
    levels = {d: categorical_order(frame[d]) if d in frame else [None] for d in ("col", "row")}
    plotter = Plotter(pyplot=False, theme={})
    order = categorical_order(frame[column]) if column in frame else []
    old_keys = _version_predates(pd, "2.2.0")
    out = []
    for r, c in itertools.product(levels["row"], levels["col"]):
        view = {"col": c, "row": r, "ax": None}
        sub = plotter._filter_subplot_data(frame, view)
        sub = sub.mask(sub.isin([np.inf, -np.inf]), np.nan).dropna()
        counts = []
        if order:
            grouped = sub.groupby([column], sort=False, as_index=False, observed=False)
            for level in order:
                pd_key = level if old_keys else (level,)
                try:
                    n = len(grouped.get_group(pd_key))
                except KeyError:
                    n = 0
                native = level.item() if hasattr(level, "item") else level
                counts.append((native, int(n)))
        key = tuple(v.item() if hasattr(v, "item") else v for v in (c, r))
        out.append((key, counts))
    return out


def undrawn_reasons(data):
    frame = pd.DataFrame(data)
    unplaced, dropped = undrawn_rows(data)
    unplaced, dropped = set(unplaced), set(dropped)
    clean = frame.mask(frame.isin([np.inf, -np.inf]), np.nan)
    dims = [d for d in ("col", "row") if d in frame]
    out = []
    for i in frame.index:
        if i in unplaced:
            bad = [d for d in dims if pd.isnull(frame.at[i, d])]
        elif i in dropped:
            bad = [c for c in frame.columns if pd.isnull(clean.at[i, c])]
        else:
            continue
        if bad:
            out.append((int(i), str(bad[0])))
    return out
