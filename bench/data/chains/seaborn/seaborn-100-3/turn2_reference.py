import pandas as pd
import matplotlib as mpl
from matplotlib.figure import Figure

from seaborn._base import HueMapping, VectorPlotter, categorical_order, variable_type
from seaborn.legend_inspection import numeric_legend_entries


def hue_map_type(values, palette=None, norm=None, input_format="long"):
    if input_format not in ("long", "wide"):
        raise ValueError("`input_format` must be 'long' or 'wide'.")
    series = pd.Series(list(values))
    # Hue columns are typed with boolean_type="categorical" (see VectorPlotter.assign_variables)
    var_type = variable_type(series, boolean_type="categorical")
    # infer_map_type does not use self
    map_type = HueMapping.infer_map_type(None, palette, norm, input_format, var_type)
    return str(map_type)


def hue_legend_labels(values, palette=None, norm=None, verbosity="auto"):
    if isinstance(verbosity, str) and verbosity not in ["auto", "brief", "full"]:
        raise ValueError("`legend` must be 'auto', 'brief', 'full', or a boolean.")
    if verbosity is False:
        return []
    values = list(values)
    map_type = hue_map_type(values, palette, norm)
    if map_type == "numeric":
        log = isinstance(norm, mpl.colors.LogNorm)
        entries = numeric_legend_entries(values, verbosity, log=log)
        return [label for _, label in entries]
    series = pd.Series(values)
    if map_type == "datetime":
        series = series.astype(str)
    return [str(level) for level in categorical_order(series)]


def semantic_legend_rows(data, x, y, hue=None, size=None, style=None, legend="auto"):
    semantics = {
        k: v for k, v in dict(hue=hue, size=size, style=style).items() if v is not None
    }
    if not legend or not semantics:
        return None
    frame = pd.DataFrame(data)
    plotter = VectorPlotter(data=frame, variables=dict(x=x, y=y, **semantics))
    for var in semantics:
        getattr(plotter, f"map_{var}")()
    plotter.legend = legend
    plotter._legend_attributes = ["color"]
    ax = Figure().add_subplot()

    def func(label, **kws):
        return mpl.lines.Line2D([], [], label=label, **kws)

    plotter.add_legend_data(ax, func)
    labels = [str(label) for _, label in plotter.legend_order]
    return str(plotter.legend_title), labels
