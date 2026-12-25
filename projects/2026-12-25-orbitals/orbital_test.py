import numpy as np
from manim import *

from style import *

A0 = 0.95
VIEW_RADIUS = 3.0
R90 = 2.661 * A0
SLICE_POINTS = 1500
CLOUD_POINTS = 1800


def random_points(rng, count, dimensions):
    directions = rng.normal(size=(count, dimensions))
    directions /= np.linalg.norm(directions, axis=1, keepdims=True)
    radii = rng.gamma(shape=dimensions, scale=A0 / 2, size=count)
    points = np.zeros((count, 3))
    points[:, :dimensions] = directions * radii[:, None]
    return points[radii < VIEW_RADIUS]


def point_cloud(points, brightness):
    # Cairo ignores alpha on point clouds, so dim by mixing with the background.
    color = interpolate_color(ManimColor(BACKGROUND), ManimColor(ELECTRON), brightness)
    cloud = PMobject(stroke_width=4)
    cloud.add_points(points, color=color)
    return cloud


class OrbitalTest(ThreeDScene):
    def construct(self):
        self.set_camera_orientation(phi=0, theta=-90 * DEGREES)
        rng = np.random.default_rng(1)

        nucleus = Dot(radius=0.11, color=NUCLEUS)
        name = caption(r"Wasserstoffatom")
        scale_note = label(r"nicht maßstäblich", CLASSICAL, 24).to_corner(UL)
        self.add_fixed_in_frame_mobjects(name, scale_note)
        self.remove(name, scale_note)
        self.play(GrowFromCenter(nucleus), FadeIn(name), FadeIn(scale_note))
        self.wait(0.3)

        orbit = DashedVMobject(
            Circle(radius=A0, color=CLASSICAL, stroke_width=LINE), num_dashes=36
        )
        angle = ValueTracker(0)
        electron = always_redraw(
            lambda: Dot(
                A0
                * np.array([np.cos(angle.get_value()), np.sin(angle.get_value()), 0]),
                radius=0.08,
                color=ELECTRON,
            )
        )
        name = self.say(name, r"Klassisches Bild: Das Elektron kreist auf einer Bahn")
        self.play(Create(orbit), FadeIn(electron), run_time=0.8)
        self.play(angle.animate.set_value(1.5 * TAU), run_time=1.8, rate_func=linear)

        name = self.say(name, r"Quantenmechanisch gibt es diese Bahn nicht")
        self.play(orbit.animate.set_color(WRONG), run_time=0.5)
        self.wait(0.3)
        electron.clear_updaters()
        self.play(
            LaggedStart(*[FadeOut(dash) for dash in orbit], lag_ratio=0.02),
            FadeOut(electron),
            run_time=1,
        )

        positions = random_points(rng, SLICE_POINTS, 2)
        shown = ValueTracker(0)
        brightness = ValueTracker(1)
        measurements = always_redraw(
            lambda: point_cloud(
                positions[: int(shown.get_value())], brightness.get_value()
            )
        )
        slice_note = label(r"Schnitt durch den Kern", CLASSICAL, 24).to_corner(UR)
        name = self.say(
            name, r"Jeder Punkt: eine Ortsmessung an einem neu präparierten Atom"
        )
        self.add_fixed_in_frame_mobjects(slice_note)
        self.remove(slice_note)
        self.add(measurements, nucleus)
        self.play(FadeIn(slice_note), run_time=0.4)
        self.play(
            shown.animate.set_value(SLICE_POINTS),
            run_time=2.8,
            rate_func=rate_functions.ease_in_quad,
        )
        axis = Arrow(ORIGIN, RIGHT * 4.4, buff=0, color=TEXT, stroke_width=THIN)
        r_label = MathTex("r", color=TEXT, font_size=LABEL_SIZE).next_to(axis, RIGHT)
        curve = FunctionGraph(
            lambda r: 2.4 * np.exp(-2 * r / A0),
            x_range=[0, 4.2],
            color=DENSITY,
            stroke_width=5,
        )
        symbol = MathTex(r"|\psi_{1s}|^2", color=DENSITY, font_size=FORMULA_SIZE)
        symbol.next_to(curve.get_start(), RIGHT, buff=0.3)
        name = self.say(name, r"Die Punktdichte folgt $|\psi|^2$")
        self.play(
            brightness.animate.set_value(0.55),
            Create(axis),
            FadeIn(r_label),
            run_time=0.8,
        )
        self.play(Create(curve), FadeIn(symbol), run_time=1.2)

        formula = MathTex(
            r"|\psi_{1s}|^2",
            r"=\frac{1}{\pi a_0^3}\,e^{-2r/a_0}",
            font_size=FORMULA_SIZE,
        ).move_to([4.4, 2.2, 0])
        formula[0].set_color(DENSITY)
        meaning = label(r"Wahrscheinlichkeit pro Volumen", DENSITY, 26)
        meaning.next_to(formula, DOWN)
        self.add_fixed_in_frame_mobjects(formula, meaning)
        self.remove(formula, meaning)
        self.play(
            ReplacementTransform(symbol, formula[0]), FadeIn(formula[1]), run_time=1
        )
        self.play(FadeIn(meaning), run_time=0.5)
        self.wait(0.8)
        measurements.clear_updaters()

        cloud = point_cloud(random_points(rng, CLOUD_POINTS, 3), 0.7)
        name = self.say(name, r"1s-Orbital: in alle Richtungen gleich")
        self.play(
            FadeOut(axis, r_label, curve, slice_note, meaning),
            run_time=0.6,
        )
        self.begin_ambient_camera_rotation(rate=0.25)
        self.move_camera(
            phi=68 * DEGREES,
            run_time=1.8,
            added_anims=[FadeOut(measurements), FadeIn(cloud)],
        )

        self.add_fixed_orientation_mobjects(nucleus)

        sphere = VGroup(
            *[
                Circle(radius=R90, color=DENSITY, stroke_width=THIN)
                .rotate(PI / 2, axis=RIGHT)
                .rotate(k * PI / 4, axis=OUT)
                for k in range(4)
            ],
            Circle(radius=R90, color=DENSITY, stroke_width=THIN),
        )
        boundary = label(r"Kugel: 90\,\% Aufenthaltswahrscheinlichkeit", DENSITY, 26)
        boundary.to_corner(UR)
        self.add_fixed_in_frame_mobjects(boundary)
        self.remove(boundary)
        self.play(Create(sphere), FadeIn(boundary), run_time=1.2)
        self.wait(1.2)

    def say(self, old, text):
        new = caption(text)
        self.add_fixed_in_frame_mobjects(new)
        self.remove(new)
        self.play(FadeOut(old), run_time=0.2)
        self.play(FadeIn(new), run_time=0.2)
        return new
