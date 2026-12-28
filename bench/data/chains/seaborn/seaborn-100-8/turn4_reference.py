import matplotlib as mpl

from seaborn.color_codes import shorthand_hex
from seaborn.palettes import color_palette
from seaborn.rcmod import set_palette, set_style


def cycle_hex(palette, n_colors=None, desat=None):
    with mpl.rc_context():
        set_palette(palette, n_colors, desat)
        cycle = mpl.rcParams["axes.prop_cycle"].by_key()["color"]
        result = [mpl.colors.to_hex(c).lower() for c in cycle]
    if not result:
        raise RuntimeError("palette setter installed an empty cycle")
    return result


def remapped_codes(palette, n_colors=None):
    baseline = dict(shorthand_hex("reset"))
    mapping = mpl.colors.colorConverter.colors
    saved = {code: mapping[code] for code in "bgrmyck"}
    try:
        with mpl.rc_context():
            set_palette(palette, n_colors, color_codes=True)
            current = [(code, mpl.colors.to_hex(code).lower()) for code in "bgrmyck"]
    finally:
        for code, value in saved.items():
            mapping[code] = value
    return [(code, hexcode) for code, hexcode in current if hexcode != baseline[code]]


def styled_context(style, palette):
    mapping = mpl.colors.colorConverter.colors
    saved = {code: mapping[code] for code in "bgrmyck"}
    try:
        with mpl.rc_context():
            set_style(style)
            before = list(mpl.rcParams["axes.prop_cycle"].by_key()["color"])
            with color_palette(palette):
                face = mpl.colors.to_hex(mpl.rcParams["axes.facecolor"]).lower()
                n = len(mpl.rcParams["axes.prop_cycle"].by_key()["color"])
                blue = mpl.colors.to_hex("b").lower()
            after = [mpl.colors.to_hex(c) for c in mpl.rcParams["axes.prop_cycle"].by_key()["color"]]
            if after != [mpl.colors.to_hex(c) for c in before]:
                raise RuntimeError("palette context did not restore the cycle")
    finally:
        for code, value in saved.items():
            mapping[code] = value
    return (face, n, blue)
