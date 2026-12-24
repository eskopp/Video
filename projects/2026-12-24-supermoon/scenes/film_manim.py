"""Style sample for the pure Manim version: from the ellipse to the apparent size."""

import numpy as np
import style
from manim import *
from style import ACCENT, BOLD, EARTH, INK, MOON, MUTED, SMALL, SUN, THIN, text

PERIGEE = 356_648
APOGEE = 406_400
MOON_RADIUS = 1_737.4
SEMI_MAJOR = (PERIGEE + APOGEE) / 2
ECCENTRICITY = (APOGEE - PERIGEE) / (APOGEE + PERIGEE)

# The drawn moon is this much too large, so that the viewing angle stays visible.
ENLARGED = 40
UNIT = 10.5 / APOGEE


def thousands(value):
    return f"{value:,.0f}".replace(",", r"\,")


class Film(Scene):
    def construct(self):
        self.camera.background_color = style.BACKGROUND
        earth, moon, ray = self.ellipse()
        self.apparent_size(earth, moon, ray)

    def ellipse(self):
        width = 3.2
        eccentricity = ValueTracker(0.0)
        angle = ValueTracker(0.6)

        def focus(side):
            return RIGHT * side * width * eccentricity.get_value()

        def point():
            height = width * np.sqrt(1 - eccentricity.get_value() ** 2)
            t = angle.get_value()
            return np.array([width * np.cos(t), height * np.sin(t), 0])

        path = always_redraw(
            lambda: Ellipse(
                2 * width,
                2 * width * np.sqrt(1 - eccentricity.get_value() ** 2),
                color=MUTED,
                stroke_width=THIN,
            )
        )
        earth = style.body(0.22, EARTH)
        earth.add_updater(lambda item: item.move_to(focus(1)))
        other = always_redraw(lambda: Dot(focus(-1), radius=0.06, color=MUTED))
        moon = style.body(0.14, MOON)
        moon.add_updater(lambda item: item.move_to(point()))
        ray = always_redraw(
            lambda: Line(focus(1), point(), color=SUN, stroke_width=BOLD)
        )
        second = always_redraw(
            lambda: Line(focus(-1), point(), color=ACCENT, stroke_width=BOLD)
        )

        # Both distances laid end to end: their sum never changes.
        start = np.array([-width, -3.3, 0])

        def part(source, offset, color):
            length = np.linalg.norm(point() - source)
            begin = start + RIGHT * offset
            return Line(begin, begin + RIGHT * length, color=color, stroke_width=BOLD)

        first_bar = always_redraw(lambda: part(focus(1), 0, SUN))
        second_bar = always_redraw(
            lambda: part(focus(-1), np.linalg.norm(point() - focus(1)), ACCENT)
        )
        total = text(r"$r_1 + r_2 = 2a$").move_to([0, -2.85, 0])

        self.play(Create(path), FadeIn(earth, moon), run_time=1)
        self.add(other)
        self.play(eccentricity.animate.set_value(0.6), run_time=1.5)
        self.play(Create(ray), Create(second), run_time=0.7)
        self.play(
            TransformFromCopy(ray, first_bar),
            TransformFromCopy(second, second_bar),
            run_time=1,
        )
        self.add(first_bar, second_bar)
        self.play(FadeIn(total), angle.animate.set_value(2.6), run_time=2)
        self.play(FadeOut(first_bar, second_bar, total, second), run_time=0.5)
        note = text("Die Mondbahn: fast ein Kreis", SMALL, MUTED).to_edge(UP)
        self.play(
            eccentricity.animate.set_value(ECCENTRICITY),
            angle.animate.set_value(TAU),
            FadeIn(note),
            run_time=2.3,
        )
        self.play(FadeOut(note, other, path), run_time=0.5)
        for item in (earth, moon, ray):
            item.clear_updaters()
        return earth, moon, ray

    def apparent_size(self, earth, moon, ray):
        eye = LEFT * 5.5 + DOWN * 0.3
        distance = ValueTracker(PERIGEE)
        radius = MOON_RADIUS * ENLARGED * UNIT

        def center():
            return eye + RIGHT * distance.get_value() * UNIT

        def half_angle():
            return np.arcsin(radius / (distance.get_value() * UNIT))

        def touch(side):
            length = distance.get_value() * UNIT * np.cos(half_angle())
            direction = [np.cos(half_angle()), side * np.sin(half_angle()), 0]
            return eye + length * np.array(direction)

        line = Line(eye, center(), color=SUN, stroke_width=BOLD)
        self.play(
            Transform(ray, line),
            earth.animate.move_to(eye),
            moon.animate.scale_to_fit_height(2 * radius).move_to(center()),
            run_time=1.3,
        )
        ray.add_updater(lambda item: item.put_start_and_end_on(eye, center()))
        moon.add_updater(lambda item: item.move_to(center()))
        sights = VGroup(
            *[
                always_redraw(
                    lambda side=side: Line(
                        eye, touch(side), color=INK, stroke_width=THIN
                    )
                )
                for side in (1, -1)
            ]
        )
        arc = always_redraw(
            lambda: Arc(
                2.2,
                -half_angle(),
                2 * half_angle(),
                arc_center=eye,
                color=ACCENT,
                stroke_width=BOLD,
            )
        )
        delta = text(r"$\delta$", color=ACCENT).move_to(eye + RIGHT * 2.5 + UP * 0.85)
        self.play(Create(sights), Create(arc), FadeIn(delta), run_time=1)

        radius_line = always_redraw(
            lambda: Line(center(), touch(1), color=ACCENT, stroke_width=BOLD)
        )
        square = always_redraw(
            lambda: RightAngle(
                Line(touch(1), eye),
                Line(touch(1), center()),
                length=0.22,
                color=MUTED,
                stroke_width=THIN,
            )
        )
        name_radius = text(r"$R$", color=ACCENT)
        name_radius.add_updater(lambda item: item.next_to(radius_line, RIGHT, buff=0.1))
        name_distance = text(r"$d$", color=SUN)
        name_distance.add_updater(lambda item: item.next_to(ray, DOWN, buff=0.15))
        self.play(
            Create(radius_line),
            FadeIn(square, name_radius, name_distance),
            run_time=0.8,
        )

        sine = MathTex(
            r"\sin\frac{\delta}{2}", "=", r"{R", r"\over", r"d}", font_size=48
        ).move_to(UP * 2.6)
        sine[2].set_color(ACCENT)
        sine[4].set_color(SUN)
        self.play(
            TransformFromCopy(delta, sine[0]),
            TransformFromCopy(name_radius, sine[2]),
            TransformFromCopy(name_distance, sine[4]),
            FadeIn(sine[1], sine[3]),
            run_time=1.5,
        )

        def readout():
            d = distance.get_value()
            minutes = np.degrees(2 * np.arcsin(MOON_RADIUS / d)) * 60
            angle = f"{minutes:.1f}".replace(".", "{,}")
            line = MathTex(
                rf"d = {thousands(d)}\,\text{{km}}",
                rf"\qquad\delta = {angle}'",
                font_size=40,
            ).move_to(DOWN * 2.7)
            line[0].set_color(SUN)
            line[1].set_color(ACCENT)
            return line

        values = always_redraw(readout)
        warning = text("Mondradius stark vergrößert", SMALL, MUTED).to_edge(DOWN)
        self.play(FadeIn(values, warning), run_time=0.5)
        self.play(distance.animate.set_value(APOGEE), run_time=1.6)
        self.play(distance.animate.set_value(PERIGEE), run_time=1.6)
        self.wait(1)
