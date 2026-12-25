import numpy as np
from manim import *

from style import *

A0 = 1.15
R90 = 2.661 * A0
SLICE_LIMIT = 3.1
CLOUD_LIMIT = 3.9
SLICE_POINTS = 1700
CLOUD_POINTS = 2000
SPLIT_X = -3.5


def random_points(rng, count, dimensions, limit):
    directions = rng.normal(size=(count, dimensions))
    directions /= np.linalg.norm(directions, axis=1, keepdims=True)
    radii = rng.gamma(shape=dimensions, scale=A0 / 2, size=count)
    points = np.zeros((count, 3))
    points[:, :dimensions] = directions * radii[:, None]
    return points[radii < limit]


def point_cloud(points, brightness):
    # Cairo ignores alpha on point clouds, so dim by mixing with the background.
    color = interpolate_color(ManimColor(BACKGROUND), ManimColor(ELECTRON), brightness)
    cloud = PMobject(stroke_width=5)
    cloud.add_points(points, color=color)
    return cloud


def relative_density(radius_in_a0):
    return np.exp(-2 * radius_in_a0)


class OrbitalTest(ThreeDScene):
    def construct(self):
        self.set_camera_orientation(
            phi=0, theta=-90 * DEGREES, zoom=1.8, frame_center=np.array([0, -0.2, 0])
        )
        rng = np.random.default_rng(1)
        center = ValueTracker(0)

        def atom_center():
            return np.array([center.get_value(), 0, 0])

        nucleus = Dot(radius=0.14, color=NUCLEUS)
        question = caption(r"Wasserstoff: Wo ist das Elektron?")
        scale_note = label(r"nicht maßstäblich", CLASSICAL, 30).to_corner(UL)
        self.fix(question, scale_note)
        self.play(
            GrowFromCenter(nucleus),
            FadeIn(question),
            FadeIn(scale_note),
            run_time=0.7,
        )
        self.wait(0.5)

        orbit = DashedVMobject(
            Circle(radius=A0, color=CLASSICAL, stroke_width=LINE), num_dashes=36
        )
        angle = ValueTracker(0)
        electron = always_redraw(
            lambda: Dot(
                A0
                * np.array([np.cos(angle.get_value()), np.sin(angle.get_value()), 0]),
                radius=0.11,
                color=ELECTRON,
            )
        )
        text = self.say(question, r"Klassisch gedacht: auf einer Kreisbahn")
        self.play(Create(orbit), FadeIn(electron), run_time=0.6)
        self.play(angle.animate.set_value(1.25 * TAU), run_time=1.3, rate_func=linear)
        text = self.say(text, r"Doch quantenmechanisch gibt es keine Bahn")
        electron.clear_updaters()
        self.play(orbit.animate.set_color(WRONG), run_time=0.4)
        self.play(
            LaggedStart(*[FadeOut(dash) for dash in orbit], lag_ratio=0.02),
            FadeOut(electron),
            run_time=0.8,
        )

        positions = random_points(rng, SLICE_POINTS, 2, SLICE_LIMIT)
        shown = ValueTracker(0)
        brightness = ValueTracker(1)
        measurements = always_redraw(
            lambda: point_cloud(
                positions[: int(shown.get_value())], brightness.get_value()
            ).shift(atom_center())
        )
        nucleus.add_updater(lambda dot: dot.move_to(atom_center()))
        slice_note = label(r"Schnitt durch den Kern", CLASSICAL, 30).to_corner(UR)
        text = self.say(text, r"Messen wir den Ort, immer an einem neuen Atom")
        self.fix(slice_note)
        self.add(measurements, nucleus)
        self.move_camera(zoom=1, run_time=0.6)
        self.play(
            shown.animate.set_value(SLICE_POINTS),
            FadeIn(slice_note),
            run_time=2.2,
            rate_func=rate_functions.ease_in_quad,
        )

        axes = Axes(
            x_range=[0, 3, 1],
            y_range=[0, 1, 0.5],
            x_length=4.8,
            y_length=3.2,
            tips=False,
            axis_config={"color": TEXT, "stroke_width": THIN},
        ).shift(
            [1.4, -1.0, 0]
            - Axes(
                x_range=[0, 3, 1], y_range=[0, 1, 0.5], x_length=4.8, y_length=3.2
            ).c2p(0, 0)
        )
        numbers = VGroup(
            *[
                MathTex(str(x), font_size=32).next_to(axes.c2p(x, 0), DOWN, buff=0.15)
                for x in (1, 2, 3)
            ],
            *[
                MathTex(y, font_size=32).next_to(axes.c2p(0, v), LEFT, buff=0.15)
                for y, v in (("0{,}5", 0.5), ("1", 1))
            ],
        )
        x_name = MathTex("r/a_0", color=TEXT, font_size=36)
        x_name.next_to(axes.c2p(3, 0), RIGHT, buff=0.15)
        y_name = MathTex(
            r"|\psi(r)|^2 / |\psi(0)|^2", color=DENSITY, font_size=36
        ).next_to(axes.c2p(0, 1), UP, buff=0.25)
        y_name.align_to(axes.c2p(0, 0), LEFT).shift(LEFT * 0.4)

        text = self.say(text, r"Wie dicht liegen die Punkte im Abstand $r$?")
        self.play(
            center.animate.set_value(SPLIT_X),
            brightness.animate.set_value(0.6),
            FadeOut(slice_note),
            run_time=0.9,
        )
        self.play(Create(axes), FadeIn(numbers, x_name, y_name), run_time=0.8)

        radius = ValueTracker(0.02)

        def on_circle():
            return atom_center() + radius.get_value() * A0 * RIGHT

        ring = always_redraw(
            lambda: Circle(
                radius=radius.get_value() * A0, color=DENSITY, stroke_width=LINE
            ).move_to(atom_center())
        )
        spoke = always_redraw(
            lambda: Line(atom_center(), on_circle(), color=TEXT, stroke_width=LINE)
        )
        r_name = always_redraw(
            lambda: MathTex("r", font_size=44).next_to(spoke, UP, buff=0.08)
        )
        curve = always_redraw(
            lambda: axes.plot(
                relative_density,
                x_range=[0, radius.get_value()],
                color=DENSITY,
                stroke_width=6,
            )
        )
        tracer = always_redraw(
            lambda: Dot(
                axes.c2p(radius.get_value(), relative_density(radius.get_value())),
                radius=0.1,
                color=DENSITY,
            )
        )
        self.add(ring, spoke, r_name, curve, tracer)
        self.play(radius.animate.set_value(1), run_time=1.2)
        self.wait(0.4)
        self.play(radius.animate.set_value(2.4), run_time=1.4)

        formula = MathTex(
            r"|\psi(r)|^2 = \frac{1}{\pi a_0^3}\, e^{-2r/a_0}",
            font_size=FORMULA_SIZE,
        ).move_to([3.8, -2.3, 0])
        formula[0][:7].set_color(DENSITY)
        exponent_r = formula[0][-4]
        rest = VGroup(*[glyph for glyph in formula[0] if glyph is not exponent_r])
        flying_r = r_name.copy().clear_updaters().set_color(DENSITY).scale(1.4)
        text = self.say(text, r"Die Dichte fällt exponentiell mit $r$")
        self.add(flying_r)
        self.play(Transform(flying_r, exponent_r), FadeIn(rest), run_time=1.2)
        self.wait(0.8)

        for mobject in (ring, spoke, r_name, curve, tracer):
            mobject.clear_updaters()
        text = self.say(text, r"In drei Dimensionen: eine kugelsymmetrische Wolke")
        self.play(
            FadeOut(ring, spoke, r_name, curve, tracer, axes, numbers, x_name, y_name),
            run_time=0.4,
        )
        # The camera frame is shifted, so compensate when pinning to the screen.
        corner_formula = VGroup(rest, flying_r).shift(UP * 0.2)
        self.remove(rest, flying_r)
        self.add_fixed_in_frame_mobjects(corner_formula)
        self.play(
            corner_formula.animate.scale(0.85).to_corner(UR),
            center.animate.set_value(0),
            run_time=0.8,
        )
        measurements.clear_updaters()
        nucleus.clear_updaters()

        cloud = point_cloud(random_points(rng, CLOUD_POINTS, 3, CLOUD_LIMIT), 0.7)
        self.begin_ambient_camera_rotation(rate=0.25)
        self.move_camera(
            phi=68 * DEGREES,
            zoom=0.85,
            run_time=1.5,
            added_anims=[FadeOut(measurements), FadeIn(cloud)],
        )
        self.add_fixed_orientation_mobjects(nucleus)

        equator = Circle(radius=R90, color=DENSITY, stroke_width=THIN)
        sphere = VGroup(
            equator,
            *[
                equator.copy().rotate(PI / 2, axis=RIGHT).rotate(k * PI / 3, axis=OUT)
                for k in range(3)
            ],
        )
        text = self.say(text, r"1s-Orbital: 90\,\% Wahrscheinlichkeit in dieser Kugel")
        self.play(Create(sphere), run_time=1)
        self.wait(0.7)

    def fix(self, *mobjects):
        self.add_fixed_in_frame_mobjects(*mobjects)
        self.remove(*mobjects)

    def say(self, old, text):
        new = caption(text)
        self.fix(new)
        self.play(FadeOut(old), run_time=0.15)
        self.play(FadeIn(new), run_time=0.15)
        return new
