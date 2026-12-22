import numpy as np
import pandas as pd
import matplotlib as mpl

from seaborn._marks.area import Area, Band
from seaborn._marks.bar import Bar
from seaborn._core.scales import Continuous
from seaborn._core.properties import Alpha
from seaborn._marks.legend_swatches import alpha_legend_faces


def bar_alpha_swatches(values, legend_values, color="C0", fill=True):
    data = pd.Series(np.asarray(values, dtype=float), name="alpha")
    scale = Continuous()._setup(data, Alpha())
    mark = Bar(color=color, fill=bool(fill))
    out = []
    for v in legend_values:
        value = float(v)
        patch = mark._legend_artist(["alpha"], value, {"alpha": scale})
        face = mpl.colors.to_hex(patch.get_facecolor(), keep_alpha=True)
        edge = mpl.colors.to_hex(patch.get_edgecolor(), keep_alpha=True)
        out.append((value, face, edge))
    return out


def legend_face_pairs(values, legend_values, fill=True):
    legend_values = [float(v) for v in legend_values]
    if not legend_values:
        return []
    area = alpha_legend_faces(values, legend_values)
    data = pd.Series(np.asarray(values, dtype=float), name="alpha")
    scale = Continuous()._setup(data, Alpha())
    mark = Bar(fill=bool(fill))
    frame = pd.DataFrame({"alpha": legend_values})
    resolved = mark._resolve_properties(frame, {"alpha": scale})
    faces = np.atleast_2d(resolved["facecolor"])
    out = []
    for (value, area_face, _edge), fc in zip(area, faces):
        patch = mark._legend_artist(["alpha"], value, {"alpha": scale})
        bar_face = mpl.colors.to_hex(patch.get_facecolor(), keep_alpha=True)
        vector_face = mpl.colors.to_hex(tuple(float(c) for c in fc), keep_alpha=True)
        assert bar_face == vector_face
        out.append((value, area_face, bar_face))
    return out


def area_outline(positions, values, orient="x", baseline=0.0, band=False):
    other = {"x": "y", "y": "x"}[orient]
    data = pd.DataFrame({
        orient: np.asarray(positions, dtype=float),
        other: np.asarray(values, dtype=float),
    })
    if band:
        mark = Band()
    else:
        mark = Area()
        data["baseline"] = float(baseline)
    data = mark._standardize_coordinate_parameters(data, orient)
    verts = mark._get_verts(data, orient)
    return [tuple(round(float(c), 4) for c in row) for row in verts]
