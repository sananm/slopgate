import numpy as np
import pandas as pd
import matplotlib as mpl
import matplotlib.figure

from seaborn._marks.dot import Dot
from seaborn._core.scales import Nominal, Continuous
from seaborn._core.properties import Color, Marker, PointSize


def dot_facecolors(levels, markers):
    n = len(levels)
    data = pd.DataFrame({
        "x": np.arange(n, dtype=float),
        "y": np.zeros(n),
        "color": list(levels),
        "marker": list(markers),
    })
    identity = {m: m for m in dict.fromkeys(markers)}
    scales = {
        "color": Nominal()._setup(data["color"], Color()),
        # Raw strings in data bypass standardization, so markers must be scaled
        "marker": Nominal(identity)._setup(data["marker"], Marker()),
    }
    resolved = Dot()._resolve_properties(data, scales)
    facecolors = np.atleast_2d(resolved["facecolor"])
    return [mpl.colors.to_hex(tuple(float(v) for v in fc), keep_alpha=True)
            for fc in facecolors]


def dot_areas(sizes, marker="o"):
    data = pd.DataFrame({"pointsize": list(sizes)})
    scale = Continuous()._setup(data["pointsize"], PointSize())
    mark = Dot(marker=marker)
    resolved = mark._resolve_properties(data, {"pointsize": scale})
    areas = np.atleast_1d(resolved["size"])
    widths = np.broadcast_to(np.atleast_1d(resolved["linewidth"]), areas.shape)
    out = []
    for a, w in zip(areas, widths):
        out.append((round(float(a), 2), float(w)))
    return out


def draw_dot_groups(groups, styles):
    n = len(groups)
    data = pd.DataFrame({
        "x": np.arange(n, dtype=float),
        "y": np.zeros(n),
        "group": list(groups),
        "marker": list(styles),
    })
    scales = {"marker": Nominal()._setup(data["marker"], Marker())}
    fig = mpl.figure.Figure()
    ax = fig.add_subplot()
    order = list(dict.fromkeys(groups))

    def split_gen():
        for g in order:
            yield {"group": g}, data[data["group"] == g], ax

    Dot()._plot(split_gen, scales, "x")
    result = []
    for g, coll in zip(order, ax.collections):
        paths = coll.get_paths()
        result.append((g, len(coll.get_offsets()), len({id(p) for p in paths})))
    return result
