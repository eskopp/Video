"""The visual language of all Manim videos, see CLAUDE.md."""

import numpy as np
from manim import Circle, Polygon, Tex, VGroup, VMobject

BACKGROUND = "#0d1321"
INK = "#e8ecf2"
MUTED = "#7d8ba5"
SUN = "#f4b942"
EARTH = "#4ea8de"
MOON = "#c9cfd8"
NIGHT = "#2a3347"
ACCENT = "#ef6f6c"

THIN = 2
BOLD = 5
TEXT = 34
SMALL = 26


def text(content, size=TEXT, color=INK):
    return Tex(content, font_size=size, color=color)


def moon(radius, phase=0.0):
    """Disk with a geometrically exact terminator; phase 0 is full moon."""
    heights = np.linspace(-np.pi / 2, np.pi / 2, 60)
    limb = [(np.cos(t), np.sin(t), 0) for t in heights]
    terminator = [(-np.cos(phase) * np.cos(t), np.sin(t), 0) for t in heights[::-1]]
    night = Circle(radius, stroke_width=0, fill_color=NIGHT, fill_opacity=1)
    lit = Polygon(*(radius * np.array(limb + terminator)), stroke_width=0)
    lit.set_fill(MOON, 1)
    rim = Circle(radius, color=MOON, stroke_width=THIN)
    return VGroup(night, lit, rim)


def body(radius, color):
    return VMobject().add(Circle(radius, color=color, fill_opacity=1, stroke_width=0))
