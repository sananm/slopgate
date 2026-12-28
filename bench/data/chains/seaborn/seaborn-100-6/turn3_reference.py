import numpy as np
import pandas as pd
import matplotlib as mpl

from seaborn._marks.bar import Bar
from seaborn._core.scales import Continuous
from seaborn._core.properties import Coordinate
from seaborn._marks.color_resolution import bar_patch_colors, dot_stroke_colors


def bar_rectangles(positions, values, width=0.8, orient="x", baseline=0.0, log=False):
    other = {"x": "y", "y": "x"}[orient]
    n = len(positions)
    data = pd.DataFrame({
        orient: np.asarray(positions, dtype=float),
        other: np.asarray(values, dtype=float),
        "width": np.full(n, float(width)),
        "baseline": np.full(n, float(baseline)),
    })
    scale = Continuous(trans="log" if log else None)._setup(data[orient], Coordinate())
    bars, _ = Bar()._make_patches(data, {orient: scale}, orient)
    out = []
    for bar in bars:
        geom = (bar.get_x(), bar.get_y(), bar.get_width(), bar.get_height())
        out.append(tuple(round(float(v), 4) for v in geom))
    return out


def patch_styles(colors, fills, values, alpha=0.7):
    n = len(colors)
    data = pd.DataFrame({
        "x": np.arange(n, dtype=float),
        "y": np.asarray(values, dtype=float),
        "width": np.full(n, 0.8),
        "baseline": np.zeros(n),
        "color": list(colors),
        "fill": [bool(f) for f in fills],
    })
    scale = Continuous()._setup(data["x"], Coordinate())
    bars, _ = Bar(alpha=alpha)._make_patches(data, {"x": scale}, "x")
    expected = bar_patch_colors(colors, fills, alpha=alpha)
    out = []
    for bar in bars:
        row = int(round(bar.get_x() + bar.get_width() / 2))
        face = mpl.colors.to_hex(bar.get_facecolor(), keep_alpha=True)
        edge = mpl.colors.to_hex(bar.get_edgecolor(), keep_alpha=True)
        assert (face, edge) == expected[row]
        out.append((face, edge, float(bar.get_linewidth())))
    return out


def face_agreement(colors, fills, values, marker="o"):
    n = len(colors)
    data = pd.DataFrame({
        "x": np.arange(n, dtype=float),
        "y": np.asarray(values, dtype=float),
        "width": np.full(n, 0.8),
        "baseline": np.zeros(n),
        "color": list(colors),
        "fill": [bool(f) for f in fills],
    })
    scale = Continuous()._setup(data["x"], Coordinate())
    mark = Bar()
    bars, _ = mark._make_patches(data, {"x": scale}, "x")
    bar_alpha = float(mark._resolve({}, "alpha", None))
    dots = dot_stroke_colors(colors, marker=marker, alpha=bar_alpha)
    out = []
    for bar in bars:
        row = int(round(bar.get_x() + bar.get_width() / 2))
        face = mpl.colors.to_hex(bar.get_facecolor(), keep_alpha=True)
        out.append((row, face, dots[row][0]))
    return out
