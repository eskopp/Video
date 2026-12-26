"""Sample of 20 s: the cylinder, Cartesian coordinates and the change to polar ones."""

from functools import lru_cache

import numpy as np
from manim import *

from cylinder import RADIUS, cylinder
from style import *
from transforms import cartesian_to_polar, polar_to_cartesian

UNIT = RADIUS / 4
CENTRE = np.array([-2.6, 0.0, 0.0])
POINT = (2.4, 1.8)


def at(x, y):
    return CENTRE + np.array([x, y, 0]) * UNIT


@lru_cache(maxsize=None)
def glyphs(text, size, color):
    return MathTex(text, font_size=size, color=color)


def tex(text, color=TEXT, size=44):
    return glyphs(text, size, color).copy()


def german(value, digits=1):
    return f"{value:.{digits}f}".replace(".", "{,}")


def curve(points, color):
    line = VMobject(stroke_color=color, stroke_width=2, stroke_opacity=0.45)
    return line.set_points_as_corners([at(*p) for p in points])


def curled(x, amount):
    """The line at x, bent step by step (amount 0 to 1) into the circle of radius |x|."""
    rho = abs(x)
    half = (1 - amount) * np.sqrt(16 - rho**2) + amount * PI * rho
    along = np.linspace(-half, half, 160)
    bend = max(amount, 1e-4) / rho
    points = np.column_stack(
        [rho - (1 - np.cos(bend * along)) / bend, np.sin(bend * along) / bend]
    )
    return points * [np.sign(x), 1]


def uprights(amount):
    """Vertical lines on both sides; each pair closes into one circle."""
    color = interpolate_color(ManimColor(COORD_X), ManimColor(RHO), amount)
    return VGroup(
        *[curve(curled(x, amount), color) for x in (-3, -2, -1, 1, 2, 3, 3.98)]
    )


def levels():
    halves = [(k, np.sqrt(16 - k**2)) for k in range(-3, 4)]
    return VGroup(*[curve([(-h, k), (h, k)], COORD_X) for k, h in halves])


def rays(amount):
    """Fan out from the positive x axis, the way the angle phi grows."""
    return VGroup(
        *[
            curve([(0, 0), polar_to_cartesian(4, amount * j * TAU / 12)], PHI)
            for j in range(1, 12)
        ]
    )


class Probe(Scene):
    def construct(self):
        elevation, turn, shift = (
            ValueTracker(0.38),
            ValueTracker(-0.7),
            ValueTracker(2.6),
        )

        def body():
            centre = CENTRE + shift.get_value() * RIGHT
            return cylinder(elevation.get_value(), turn.get_value(), centre)

        solid = always_redraw(body)
        self.play(FadeIn(solid, scale=0.9), run_time=1.2)
        self.play(turn.animate.set_value(-0.15), run_time=1.6)
        self.play(
            elevation.animate.set_value(PI / 2),
            turn.animate.set_value(0),
            run_time=2.6,
        )
        self.play(shift.animate.set_value(0), run_time=1)
        solid.clear_updaters()

        axes = VGroup(
            Arrow(at(-4.6, 0), at(4.8, 0), buff=0, stroke_width=4, color=COORD_X),
            Arrow(at(0, -4.6), at(0, 4.8), buff=0, stroke_width=4, color=COORD_Y),
        )
        names = VGroup(
            tex("x", COORD_X).next_to(axes[0], RIGHT, buff=0.15),
            tex("y", COORD_Y).next_to(axes[1], RIGHT, buff=0.1).align_to(axes[1], UP),
        )
        circles, flat_lines = uprights(0), levels()
        self.play(
            LaggedStart(*[Create(line) for line in [*circles, *flat_lines]]),
            *[GrowArrow(a) for a in axes],
            FadeIn(names),
            run_time=1.8,
        )

        angle = ValueTracker(cartesian_to_polar(*POINT)[1])

        def place():
            return polar_to_cartesian(3, angle.get_value())

        def projections():
            x, y = place()
            return VGroup(
                DashedLine(at(x, y), at(x, 0), color=TEXT, stroke_width=2),
                DashedLine(at(x, y), at(0, y), color=TEXT, stroke_width=2),
                Line(at(0, 0), at(x, 0), color=COORD_X, stroke_width=9),
                Line(at(0, 0), at(0, y), color=COORD_Y, stroke_width=9),
            )

        def point():
            x, y = place()
            name = tex("P", size=42).move_to(
                at(*polar_to_cartesian(3.6, angle.get_value()))
            )
            return VGroup(Dot(at(x, y), radius=0.11, color=TEXT), name)

        def cartesian_values():
            x, y = place()
            return (
                VGroup(
                    tex(rf"x = {german(x)}", COORD_X, 56),
                    tex(rf"y = {german(y)}", COORD_Y, 56),
                )
                .arrange(RIGHT, buff=0.8)
                .move_to([3.7, 1.3, 0])
            )

        dot, drop = always_redraw(point), always_redraw(projections)
        flat = always_redraw(cartesian_values)
        self.play(FadeIn(dot, scale=2), run_time=0.5)
        self.play(Create(drop), run_time=1.1)
        self.play(FadeIn(flat, shift=0.3 * LEFT), run_time=0.7)
        self.wait(0.6)

        self.play(
            UpdateFromAlphaFunc(circles, lambda m, a: m.become(uprights(a))),
            FadeOut(flat_lines),
            drop.animate.set_opacity(0.3),
            run_time=1.6,
        )
        fan = rays(0)
        self.play(
            UpdateFromAlphaFunc(fan, lambda m, a: m.become(rays(a))), run_time=1.0
        )

        def radius():
            x, y = place()
            phi = angle.get_value()
            label = tex(r"\rho", RHO, 52).move_to(
                at(x / 2, y / 2) + 0.32 * np.array([-np.sin(phi), np.cos(phi), 0])
            )
            return VGroup(Line(at(0, 0), at(x, y), color=RHO, stroke_width=8), label)

        def bend():
            phi = angle.get_value()
            arc = Arc(radius=0.75, angle=phi, arc_center=at(0, 0), color=PHI)
            label = tex(r"\varphi", PHI, 48).move_to(
                at(0, 0) + 1.2 * np.array([np.cos(phi / 2), np.sin(phi / 2), 0])
            )
            return VGroup(arc.set_stroke(width=7), label)

        def polar_values():
            degrees = np.degrees(angle.get_value())
            return (
                VGroup(
                    tex(rf"\rho = {german(3)}", RHO, 56),
                    tex(rf"\varphi = {german(degrees, 0)}^\circ", PHI, 56),
                )
                .arrange(RIGHT, buff=0.8)
                .move_to([3.7, -0.3, 0])
            )

        ray, arc = always_redraw(radius), always_redraw(bend)
        curved = always_redraw(polar_values)
        self.play(Create(ray), run_time=0.8)
        self.play(Create(arc), FadeIn(curved, shift=0.3 * LEFT), run_time=0.8)
        same = tex(r"\text{derselbe Punkt, zwei Beschreibungen}", size=36)
        same.move_to([3.7, -2.0, 0])
        self.play(FadeIn(same), run_time=0.5)
        self.play(angle.animate.set_value(np.radians(143)), run_time=2.4)
        self.wait(0.8)
