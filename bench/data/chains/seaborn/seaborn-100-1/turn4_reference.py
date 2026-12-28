import itertools
import pandas as pd
from seaborn._core.draw_order import row_values_by_group
from seaborn._core.plot import Plotter
from seaborn._core.rules import categorical_order


def facet_row_values(data, column, prop, values=None):
    frame = pd.DataFrame(data)
    dims = [d for d in ("col", "row") if d in frame]
    levels = {d: categorical_order(frame[d]) if d in dims else [None] for d in ("col", "row")}
    plotter = Plotter(pyplot=False, theme={})
    drawn = row_values_by_group(frame.drop(columns=dims), column, prop, values)
    out = []
    for r, c in itertools.product(levels["row"], levels["col"]):
        view = {"col": c, "row": r, "ax": None}
        kept = set(plotter._filter_subplot_data(frame, view).index)
        key = tuple(v.item() if hasattr(v, "item") else v for v in (c, r))
        out.append((key, [(i, v) for i, v in drawn if i in kept]))
    return out


def facet_row_counts(data):
    frame = pd.DataFrame(data)
    levels = {d: categorical_order(frame[d]) if d in frame else [None] for d in ("col", "row")}
    views = [
        {"col": c, "row": r, "ax": None}
        for r, c in itertools.product(levels["row"], levels["col"])
    ]
    plotter = Plotter(pyplot=False, theme={})
    split = plotter._setup_split_generator([], frame, views)
    drawn = {}
    for keys, subset, _ in split():
        drawn[(keys.get("col"), keys.get("row"))] = len(subset)
    out = []
    for view in views:
        n = len(plotter._filter_subplot_data(frame, view))
        key = tuple(v.item() if hasattr(v, "item") else v for v in (view["col"], view["row"]))
        out.append((key, n, drawn.get((view["col"], view["row"]), 0)))
    return out


def undrawn_rows(data):
    frame = pd.DataFrame(data)
    levels = {d: categorical_order(frame[d]) if d in frame else [None] for d in ("col", "row")}
    views = [
        {"col": c, "row": r, "ax": None}
        for r, c in itertools.product(levels["row"], levels["col"])
    ]
    plotter = Plotter(pyplot=False, theme={})
    placed, drawn = set(), set()
    for view in views:
        placed.update(plotter._filter_subplot_data(frame, view).index)
    for _, subset, _ in plotter._setup_split_generator([], frame, views)():
        drawn.update(subset.index)
    unplaced = [int(i) for i in frame.index if i not in placed]
    dropped = [int(i) for i in frame.index if i in placed and i not in drawn]
    return (unplaced, dropped)
