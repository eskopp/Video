"""The vertical short, rendered with `make short`."""

from pathlib import Path

import common
from common import *

config.frame_width, config.frame_height = 9, 16
common.CENTRE = np.array([0.0, 1.6, 0.0])
PHI0 = np.arctan2(POINT[1], POINT[0])


def below(*rows, top=-2.5, buff=0.4):
    group = VGroup(*rows).arrange(DOWN, buff=buff)
    return group.move_to([0, top, 0], UP)


class Short(FilmScene):
    def construct(self):
        centre = common.CENTRE
        camera = Camera3D(0.38, -0.7, centre)
        solid = always_redraw(camera.cylinder)
        question = below(
            words("Wie beschreibt man", 56), words("einen Punkt darauf?", 56), buff=0.25
        )
        with self.say("Wie beschreibt man einen Punkt auf diesem Zylinder?"):
            self.play(FadeIn(solid, scale=0.9), FadeIn(question), run_time=1)
            self.play(camera.turn.animate.set_value(0.2), run_time=3)

        axes, grid = plane_axes(), square_grid()
        with self.say("Von oben ist die Grundfläche ein Kreis."):
            self.play(*camera.to(PI / 2, 0, centre, 1, run_time=2.5), FadeOut(question))
        solid.clear_updaters()

        dot, drop = dot_at(*POINT[:2]), legs(*POINT[:2])
        cartesian = below(
            eq("x", "=", "2{,}4", size=80), eq("y", "=", "1{,}8", size=80)
        )
        with self.say("Kartesisch: so weit nach rechts, so weit nach oben."):
            self.play(FadeOut(solid), run_time=0.5)
            self.play(*[GrowArrow(a) for a in axes[0]], FadeIn(axes[1]), run_time=1)
            self.play(Create(grid), run_time=1.5)
            self.play(FadeIn(dot, scale=2), Create(drop), run_time=1)
            self.play(FadeIn(cartesian), run_time=0.7)

        sweep = ValueTracker(0.001)
        pointer = always_redraw(lambda: sweep_arm(sweep.get_value()))
        rings = always_redraw(lambda: sweep_circles(sweep.get_value()))
        fan = always_redraw(lambda: sweep_spokes(sweep.get_value()))
        with self.say(
            "Jetzt ordnen wir die Fläche neu. Die Linien werden zu Kreisen, "
            "und vom Ursprung gehen Strahlen aus."
        ):
            self.play(
                grid.animate.set_stroke(opacity=0.3),
                drop.animate.set_opacity(0.3),
                FadeOut(cartesian),
                run_time=0.8,
            )
            grid.add_updater(
                lambda m: m.become(
                    square_grid(sweep.get_value()).set_stroke(opacity=0.3)
                )
            )
            self.add(rings, fan, pointer, dot)
            self.play(sweep.animate.set_value(TAU), run_time=5, rate_func=smooth)
        for moving in (grid, pointer, rings, fan):
            moving.clear_updaters()
        self.remove(grid)
        self.play(FadeOut(pointer), run_time=0.4)

        ray, arc = radius_arrow(3, PHI0), angle_arc(PHI0)
        polar = below(
            eq(r"\rho", "=", "3", size=80),
            eq(r"\varphi", r"\approx", r"37^\circ", size=80),
        )
        with self.say("Derselbe Punkt hat nun einen Abstand und einen Winkel."):
            self.play(Create(ray), Create(arc), FadeIn(polar), run_time=1.5)

        back = below(
            eq("x", "=", r"\rho", r"\cos", r"\varphi", size=80),
            eq("y", "=", r"\rho", r"\sin", r"\varphi", size=80),
        )
        with self.say("Und das Dreieck verrät den Weg zurück."):
            self.play(FadeOut(polar, shift=0.3 * UP), run_time=0.5)
            self.play(drop.animate.set_opacity(1), FadeIn(back), run_time=1)

        body = ValueTracker(1)
        solid = always_redraw(lambda: camera.cylinder(body.get_value()))
        self.remove(*[m for m in self.mobjects if m not in (back,)])
        flat = VGroup(rings, fan, axes, drop, ray, arc, dot)
        self.add(solid, flat, back)
        self.play(FadeOut(flat, back), run_time=0.6)
        self.play(
            *camera.to(0.42, -0.6, centre, 1, run_time=2),
            body.animate(run_time=2).set_value(0.3),
        )

        tip = camera.point(*POINT)
        foot = camera.point(POINT[0], POINT[1], 0)
        point = VGroup(
            camera.axes(),
            path([camera.point(0, 0, 0), foot], RHO, 8),
            DashedLine(foot, tip, color=COORD_Z, stroke_width=5),
            Dot(tip, radius=0.11, color=TEXT),
        )
        triple = below(
            eq("(", r"\rho", ",", r"\;", r"\varphi", ",", r"\;", "z", ")", size=80),
            words("Zylinderkoordinaten", 40, MUTED),
        )
        with self.say("Mit der Höhe z entstehen Zylinderkoordinaten."):
            self.play(FadeIn(point, triple), run_time=1)

        height = (r",\;", "|", "z", "|", r"\le", r"\tfrac{h}{2}")
        compare = below(
            eq("x^2", "+", "y^2", r"\le", "R^2", *height, size=62),
            eq(r"\rho", r"\le", "R", *height, size=80),
            buff=0.5,
            top=-2.1,
        )
        with self.say(
            "Und der Zylinder? Kartesisch braucht er Quadrate, "
            "hier genügt rho kleiner gleich R."
        ):
            self.play(FadeOut(point, triple), body.animate.set_value(1), run_time=1)
            self.play(FadeIn(compare[0]), run_time=1)
            self.wait(1)
            self.play(FadeIn(compare[1], scale=1.3), run_time=1)

        more = below(
            words("Kugelkoordinaten, atan2 und mehr:", 40, MUTED),
            words("im ganzen Video", 52),
            top=-5.3,
            buff=0.25,
        )
        self.play(FadeIn(more), run_time=0.8)
        self.wait(2)
        self.write_narration(Path(__file__).with_name("narration_short.md"))
        self.write_starts()
