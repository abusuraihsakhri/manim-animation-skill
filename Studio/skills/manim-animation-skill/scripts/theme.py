"""Graphite palette for animation, diagrams and QA."""

VERSION = "2.0"
MODE = "graphite"
BASE = {
    "BG": "#101318",
    "SURFACE": "#181E27",
    "SURFACE_HIGH": "#222A35",
    "INK": "#F2F4F8",
    "MUTED": "#AAB4C4",
    "SUBTLE": "#687587",
    "GRID": "#353E4C",
    "AXIS": "#687587",
    "WHITE": "#FFFFFF",
    "BLACK": "#000000",
    "MINT": "#5BD6C0",
    "BLUE": "#7EA6FF",
    "VIOLET": "#B7A0F8",
    "AMBER": "#FFC66D",
    "CORAL": "#F18488",
    "GREEN": "#A6D977",
    "CYAN": "#65CFEF",
    "PINK": "#E9A1D1",
    "ORANGE": "#F5A37A",
    "INDIGO": "#8F91E8",
    "LIME": "#D5DD80",
    "ROSE": "#D98EA7",
}
# Dark, mid, signature, pale: use dark shades for fills, pale for focal points.
FAMILIES = {
    "MINT": ("#245D55", "#3A9D8D", "#5BD6C0", "#A5F3E3"),
    "BLUE": ("#304779", "#5279C4", "#7EA6FF", "#B9CEFF"),
    "VIOLET": ("#4E397D", "#8264C1", "#B7A0F8", "#DDD1FF"),
    "AMBER": ("#80551F", "#C28C42", "#FFC66D", "#FFE2AF"),
    "CORAL": ("#793B45", "#BC5B65", "#F18488", "#FFC2C5"),
    "GREEN": ("#3C5833", "#719D52", "#A6D977", "#D8F3B8"),
    "CYAN": ("#23566D", "#398EAA", "#65CFEF", "#B8EDFF"),
    "PINK": ("#69415F", "#AD6A98", "#E9A1D1", "#F9D1EA"),
    "ORANGE": ("#79452D", "#BD7650", "#F5A37A", "#FFD1B5"),
    "INDIGO": ("#3E4278", "#6267B3", "#8F91E8", "#CACBFF"),
    "LIME": ("#5B602D", "#969D4C", "#D5DD80", "#F0F3BA"),
    "ROSE": ("#623A4B", "#9E6075", "#D98EA7", "#F4CEDB"),
}
PALETTE = dict(BASE)
for family, shades in FAMILIES.items():
    PALETTE.update({f"{family}_{i}": c for i, c in zip((300, 500, 700, 900), shades)})
ALIASES = {
    "TEAL": "MINT",
    "GOLD": "AMBER",
    "RED": "CORAL",
    "PURPLE": "VIOLET",
    "DARK_CARD": "SURFACE",
    "BACKGROUND": "BG",
    "TEXT_PRIMARY": "INK",
    "TEXT_SECONDARY": "MUTED",
    "INPUT": "BLUE",
    "HIDDEN": "VIOLET",
    "ACTIVE": "MINT",
    "OUTPUT": "AMBER",
    "ERROR": "CORAL",
    "SUCCESS": "GREEN",
    "POSITIVE": "MINT",
    "NEGATIVE": "CORAL",
    "INACTIVE": "GRID",
    "WARNING": "AMBER",
}
PALETTE.update({a: PALETTE[b] for a, b in ALIASES.items()})


def rgb(hex_color):
    h = hex_color.lstrip("#")
    if len(h) != 6:
        raise ValueError("Expected six-digit hex")
    return tuple(int(h[i : i + 2], 16) for i in (0, 2, 4))


def bgr(hex_color):
    return rgb(hex_color)[::-1]


# Every colour exposes NAME_HEX, NAME_RGB and NAME_BGR, including legacy aliases.
for name, color in PALETTE.items():
    globals()[name + "_HEX"] = color
    globals()[name + "_RGB"] = rgb(color)
    globals()[name + "_BGR"] = bgr(color)

FEATURE_COLORS = tuple(
    PALETTE[n]
    for n in (
        "AMBER",
        "MINT",
        "BLUE",
        "VIOLET",
        "CORAL",
        "GREEN",
        "CYAN",
        "PINK",
        "ORANGE",
        "INDIGO",
        "LIME",
        "ROSE",
    )
)
FEATURE_COLORS_RGB = tuple(map(rgb, FEATURE_COLORS))
FEATURE_COLORS_BGR = tuple(map(bgr, FEATURE_COLORS))
# Ordered stops, not categorical colours. Signed map zero is the centre.
COLOR_MAPS = {
    "activation": ("#181E27", "#245D55", "#3A9D8D", "#5BD6C0", "#A5F3E3"),
    "attention": ("#181E27", "#304779", "#5279C4", "#7EA6FF", "#B9CEFF"),
    "loss": ("#181E27", "#793B45", "#BC5B65", "#F18488", "#FFC2C5"),
    "signed": ("#F18488", "#793B45", "#222A35", "#245D55", "#5BD6C0"),
    "magnitude": ("#181E27", "#4E397D", "#8264C1", "#B7A0F8", "#DDD1FF"),
    "probability": ("#181E27", "#304779", "#5279C4", "#5BD6C0", "#E5FAF4"),
}


def sample_map(name, value, channel="rgb"):
    """Interpolate a normalized value [0,1]; signed zero maps to 0.5."""
    stops = COLOR_MAPS[name]
    if channel not in ("rgb", "bgr", "hex"):
        raise ValueError("Unknown channel")
    v = max(0.0, min(1.0, float(value))) * (len(stops) - 1)
    i = min(int(v), len(stops) - 2)
    t = v - i
    c = tuple(round(a + (b - a) * t) for a, b in zip(rgb(stops[i]), rgb(stops[i + 1])))
    return (
        c if channel == "rgb" else c[::-1] if channel == "bgr" else "#%02X%02X%02X" % c
    )


SAFE_MARGIN = 96
MIN_GAP = 32
GRID_OPACITY = 0.40
INACTIVE_OPACITY = 0.23
MAIN_STROKE = 4
FONT_SIZES = {
    "title": 74,
    "body": 40,
    "annotation": 36,
    "label": 32,
    "equation": 76,
    "small_math": 46,
}
FONT_NAMES = {
    "title": "garamond",
    "body": "sans",
    "annotation": "kalam",
    "code": "mono",
    "math": "math",
}
__all__ = [n for n in globals() if n.endswith(("_HEX", "_RGB", "_BGR"))] + [
    "VERSION",
    "MODE",
    "PALETTE",
    "FAMILIES",
    "FEATURE_COLORS",
    "COLOR_MAPS",
    "sample_map",
    "rgb",
    "bgr",
    "SAFE_MARGIN",
    "MIN_GAP",
    "GRID_OPACITY",
    "INACTIVE_OPACITY",
    "MAIN_STROKE",
    "FONT_SIZES",
    "FONT_NAMES",
]
