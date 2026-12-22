import numpy as np
import pandas as pd
import matplotlib as mpl
from matplotlib.figure import Figure

from seaborn.categorical import stripplot
from seaborn.utils import locator_to_legend_entries, move_legend


def numeric_legend_entries(values, verbosity="auto", log=False):
    if isinstance(verbosity, str) and verbosity not in ["auto", "brief", "full"]:
        raise ValueError("`legend` must be 'auto', 'brief', 'full', or a boolean.")
    if verbosity is False:
        return []
    if verbosity is True:
        verbosity = "auto"
    series = pd.Series(list(values)).infer_objects().dropna()
    if series.empty:
        return []
    levels = list(np.sort(series.unique()))
    brief_ticks = 6
    brief = verbosity == "brief" or (verbosity == "auto" and len(levels) > brief_ticks)
    if not brief:
        return [(float(level), str(level)) for level in levels]
    if log:
        locator = mpl.ticker.LogLocator(numticks=brief_ticks)
    else:
        locator = mpl.ticker.MaxNLocator(nbins=brief_ticks)
    limits = min(levels), max(levels)
    raw, formatted = locator_to_legend_entries(locator, limits, series.dtype)
    return [(float(level), str(label)) for level, label in zip(raw, formatted)]


def categorical_legend_labels(data, x, y, hue=None, legend="auto"):
    frame = pd.DataFrame(data)
    fig = Figure()
    ax = fig.add_subplot()
    stripplot(data=frame, x=x, y=y, hue=hue, legend=legend, ax=ax)
    leg = ax.get_legend()
    if leg is None:
        return None
    title = leg.get_title().get_text()
    labels = [text.get_text() for text in leg.get_texts()]
    return title, labels


def relocated_legend(data, x, y, hue, loc, **kwargs):
    frame = pd.DataFrame(data)
    fig = Figure()
    ax = fig.add_subplot()
    stripplot(data=frame, x=x, y=y, hue=hue, ax=ax)
    if ax.get_legend() is None:
        return None
    move_legend(ax, loc, **kwargs)
    leg = ax.get_legend()
    title = leg.get_title().get_text()
    labels = [text.get_text() for text in leg.get_texts()]
    return title, labels, bool(leg.get_frame_on())
