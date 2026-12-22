import matplotlib as mpl

from seaborn.palettes import set_color_codes
from seaborn.rcmod import set_theme
from seaborn.swatch_geometry import strip_size
from seaborn.swatch_tools import swatch_layout


def shorthand_hex(palette="deep"):
    codes = "bgrmyck"
    mapping = mpl.colors.colorConverter.colors
    saved = {code: mapping[code] for code in codes}
    try:
        set_color_codes(palette)
        result = [(code, mpl.colors.to_hex(code)) for code in codes]
    finally:
        for code, value in saved.items():
            mapping[code] = value
    return result


def code_offsets(palette):
    assigned = shorthand_hex(palette)
    layout = swatch_layout(palette)
    if not layout:
        raise RuntimeError("palette produced an empty strip")
    result = []
    for code, hexcode in assigned:
        left = next((x for x, h in layout if h == hexcode), None)
        result.append((code, left))
    return result


def themed_strip(palette):
    mapping = mpl.colors.colorConverter.colors
    saved = {code: mapping[code] for code in "bgrmyck"}
    try:
        with mpl.rc_context():
            set_theme(palette=palette)
            width, height = strip_size(None)
            blue = mpl.colors.to_hex("b")
    finally:
        for code, value in saved.items():
            mapping[code] = value
    return (width, height, blue)
