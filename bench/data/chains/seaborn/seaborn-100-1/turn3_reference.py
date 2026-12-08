import numpy as np
import pandas as pd
from seaborn._core.group_levels import group_value_grid
from seaborn._core.plot import Plotter
from seaborn._core.properties import PROPERTIES
from seaborn._core.rules import categorical_order
from seaborn._core.scales import Nominal


def drawn_groups(data, mappings):
    frame = pd.DataFrame(data)
    names = [v for v in mappings if v in frame]
    plotter = Plotter(pyplot=False, theme={})
    plotter._scales = {v: Nominal() for v in names}
    split = plotter._setup_split_generator(
        names, frame, [{"col": None, "row": None, "ax": None}]
    )
    table = dict(group_value_grid(data, mappings))
    rows = []
    for sub_vars, subset, _ in split():
        combo = tuple(
            sub_vars[v].item() if hasattr(sub_vars[v], "item") else sub_vars[v]
            for v in names
        )
        rows.append((combo, len(subset), table.get(combo, ())))
    return rows


def skipped_groups(data, mappings):
    frame = pd.DataFrame(data)
    names = [v for v in mappings if v in frame]
    plotter = Plotter(pyplot=False, theme={})
    plotter._scales = {v: Nominal() for v in names}
    split = plotter._setup_split_generator(
        names, frame, [{"col": None, "row": None, "ax": None}]
    )
    drawn = set()
    for sub_vars, _, _ in split():
        drawn.add(tuple(
            sub_vars[v].item() if hasattr(sub_vars[v], "item") else sub_vars[v]
            for v in names
        ))
    return [combo for combo, _ in group_value_grid(data, mappings) if combo not in drawn]


def row_values_by_group(data, column, prop, values=None):
    frame = pd.DataFrame(data)
    if column not in frame:
        return []
    p = PROPERTIES[prop]
    scale = Nominal(values)
    levels = categorical_order(frame[column], scale.order)
    mapping = p._get_nominal_mapping(scale, frame[column])
    plotter = Plotter(pyplot=False, theme={})
    plotter._scales = {column: scale}
    split = plotter._setup_split_generator(
        [column], frame, [{"col": None, "row": None, "ax": None}]
    )
    out = []
    for _, subset, _ in split():
        codes = np.array([levels.index(v) for v in subset[column]], float)
        mapped = mapping(codes)
        out.extend((int(i), round(float(v), 4)) for i, v in zip(subset.index, mapped))
    return out
