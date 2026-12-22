import numpy as np
import pandas as pd
import matplotlib as mpl

from seaborn._marks.bar import Bar
from seaborn._marks.dot import Dot
from seaborn._marks.base import resolve_color
from seaborn._marks.dot_rendering import dot_facecolors
from seaborn._core.scales import Nominal
from seaborn._core.properties import Color
from seaborn._core.rules import categorical_order


def bar_patch_colors(colors, fills, alpha=0.7):
    data = pd.DataFrame({"color": list(colors), "fill": [bool(f) for f in fills]})
    mark = Bar(alpha=alpha)
    resolved = mark._resolve_properties(data, {})
    faces = np.atleast_2d(resolved["facecolor"])
    edges = np.atleast_2d(resolved["edgecolor"])
    out = []
    for fc, ec in zip(faces, edges):
        out.append((
            mpl.colors.to_hex(tuple(float(v) for v in fc), keep_alpha=True),
            mpl.colors.to_hex(tuple(float(v) for v in ec), keep_alpha=True),
        ))
    return out


def dot_stroke_colors(colors, marker="o", edgecolor="black", alpha=1.0):
    data = pd.DataFrame({"color": list(colors)})
    mark = Dot(marker=marker, edgecolor=edgecolor, alpha=alpha)
    resolved = mark._resolve_properties(data, {})
    faces = np.atleast_2d(resolved["facecolor"])
    edges = np.atleast_2d(resolved["edgecolor"])
    widths = np.broadcast_to(np.atleast_1d(resolved["linewidth"]), (len(faces),))
    out = []
    for fc, ec, lw in zip(faces, edges, widths):
        out.append((
            mpl.colors.to_hex(tuple(float(v) for v in fc), keep_alpha=True),
            mpl.colors.to_hex(tuple(float(v) for v in ec), keep_alpha=True),
            float(lw),
        ))
    return out


def swatch_table(levels, markers):
    dot_hex = dot_facecolors(levels, markers)
    data = pd.DataFrame({"color": list(levels)})
    scale = Nominal()._setup(data["color"], Color())
    mark = Bar()
    resolved = mark._resolve_properties(data, {"color": scale})
    bar_faces = np.atleast_2d(resolved["facecolor"])
    # Cross-check that Bar's face color starts from the shared color resolver
    base = np.atleast_2d(resolve_color(mark, data, "", {"color": scale}))
    assert np.allclose(base[:, :3], bar_faces[:, :3])
    out = []
    for level in categorical_order(data["color"]):
        i = list(levels).index(level)
        bar_hex = mpl.colors.to_hex(tuple(float(v) for v in bar_faces[i]), keep_alpha=True)
        out.append((level, dot_hex[i], bar_hex))
    return out
