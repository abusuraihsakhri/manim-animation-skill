"""Optional helpers for local Manim CE; no import from raster renderer needed."""

from manim import config, Text, MathTex
from theme import BG_HEX, INK_HEX


def configure_course():
    config.background_color = BG_HEX
    # CLI resolution/fps remain authoritative for draft and final renders.


def _role_text(s, font, size, **kwargs):
    opts = dict(font_size=size, color=INK_HEX)
    opts.update(kwargs)
    if "font" in opts and opts["font"] != font:
        raise ValueError("Font conflicts with mandatory typography role")
    opts["font"] = font
    return Text(s, **opts)


def heading(s, **kwargs):
    return _role_text(s, "EB Garamond", 54, **kwargs)


def annotation(s, **kwargs):
    return _role_text(s, "Kalam", 36, **kwargs)


def emphasis(s, **kwargs):
    kwargs["weight"] = "BOLD"
    return _role_text(s, "Kalam", 36, **kwargs)


def graph_label(s, **kwargs):
    return _role_text(s, "Kalam", 32, **kwargs)


def technical_label(s, **kwargs):
    return _role_text(s, "Inter", 32, **kwargs)


def code_readout(s, **kwargs):
    return _role_text(s, "JetBrains Mono", 34, **kwargs)


def equation(*parts, **kwargs):
    kwargs.setdefault("color", INK_HEX)
    return MathTex(*parts, **kwargs)


def check_safe(*objects, horizontal=0.05, vertical=0.05):
    """Static world-space check at the default camera. Moving cameras need their own screen-space checks."""
    x = config.frame_width * (0.5 - horizontal)
    y = config.frame_height * (0.5 - vertical)
    for ob in objects:
        if (
            ob.get_left()[0] < -x
            or ob.get_right()[0] > x
            or ob.get_bottom()[1] < -y
            or ob.get_top()[1] > y
        ):
            raise ValueError(f"Object outside safe frame: {ob}")


def check_independent(a, b, gap_px=32):
    """Use only for independent objects; intentional overlays do not qualify."""
    gx = gap_px * config.frame_width / 1920
    gy = gap_px * config.frame_height / 1080
    if not (
        a.get_right()[0] + gx <= b.get_left()[0]
        or b.get_right()[0] + gx <= a.get_left()[0]
        or a.get_top()[1] + gy <= b.get_bottom()[1]
        or b.get_top()[1] + gy <= a.get_bottom()[1]
    ):
        raise ValueError("Independent objects overlap or are too close")
