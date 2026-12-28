import pandas as pd

from seaborn._base import VectorPlotter
from seaborn.hue_color_diagnostics import column_roles


def categorical_axis_levels(values, order=None, formatter=None):
    frame = pd.DataFrame({"x": pd.Series(list(values))})
    plotter = VectorPlotter(data=frame, variables={"x": "x"})
    if order is not None:
        order = list(order)
    plotter.scale_categorical("x", order=order, formatter=formatter)
    levels = plotter.var_levels["x"]
    return [str(level) for level in levels]


def excluded_column_axes(data):
    frame = pd.DataFrame(data)
    rows = []
    for name, role, n_levels in column_roles(frame):
        if role == "numeric":
            rows.append((name, role, None))
            continue
        col = next(c for c in frame.columns if str(c) == name)
        sub = pd.DataFrame({"x": frame[col]})
        plotter = VectorPlotter(data=sub, variables={"x": "x"})
        plotter.scale_categorical("x")
        labels = tuple(str(level) for level in plotter.var_levels["x"])
        rows.append((name, role, labels))
    return rows


def categorical_axis_state(data, var, order=None):
    frame = pd.DataFrame(data)
    plotter = VectorPlotter(data=frame, variables={"x": var})
    var_type = str(plotter.var_types["x"])
    if order is not None:
        order = list(order)
    plotter.scale_categorical("x", order=order)
    fixed = bool(plotter._var_ordered["x"])
    counts = plotter.plot_data["x"].dropna().value_counts()
    table = []
    for level in plotter.var_levels["x"]:
        table.append((str(level), int(counts.get(level, 0))))
    return var_type, fixed, table