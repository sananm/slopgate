import numpy as np
import pandas as pd
import matplotlib as mpl

from seaborn._marks.area import Area, Band
from seaborn._core.scales import Nominal, Continuous
from seaborn._core.properties import Color, Alpha
from seaborn._core.rules import categorical_order
from seaborn._marks.bar_inspection import face_agreement


def area_legend_swatches(levels, fill=True, band=False):
    data = pd.Series(list(levels), name="color")
    scale = Nominal()._setup(data, Color())
    mark = (Band if band else Area)(fill=bool(fill))
    out = []
    for level in categorical_order(data):
        patch = mark._legend_artist(["color"], level, {"color": scale})
        face = mpl.colors.to_hex(patch.get_facecolor(), keep_alpha=True)
        edge = mpl.colors.to_hex(patch.get_edgecolor(), keep_alpha=True)
        out.append((level, face, edge, float(patch.get_linewidth())))
    return out


def legend_fill_agreement(colors, fills, values):
    drawn = face_agreement(colors, fills, values)
    # Literal strings would bypass standardization in the legend path,
    # so route colors through an identity nominal scale
    identity = {c: c for c in dict.fromkeys(colors)}
    series = pd.Series(list(colors), name="color")
    scale = Nominal(identity)._setup(series, Color())
    out = []
    for row, bar_face, _dot_face in drawn:
        mark = Area(fill=bool(fills[row]))
        patch = mark._legend_artist(["color"], colors[row], {"color": scale})
        legend_face = mpl.colors.to_hex(patch.get_facecolor(), keep_alpha=True)
        out.append((int(row), bar_face, legend_face))
    return out


def alpha_legend_faces(values, legend_values):
    data = pd.Series(np.asarray(values, dtype=float), name="alpha")
    scale = Continuous()._setup(data, Alpha())
    mark = Area()
    out = []
    for v in legend_values:
        value = float(v)
        patch = mark._legend_artist(["alpha"], value, {"alpha": scale})
        face = mpl.colors.to_hex(patch.get_facecolor(), keep_alpha=True)
        edge = mpl.colors.to_hex(patch.get_edgecolor(), keep_alpha=True)
        out.append((value, face, edge))
    return out
