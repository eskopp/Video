"""Christmas supermoon 2026 with Manim. All distances in km, see ../sources.md."""

import astro
import numpy as np
from astro import SKY, AMBER, MUTED, SHADOW, label
from manim import *

FULL_MOON = 356_742
FARTHEST_2026 = 406_134
PERIGEE = 356_648
APOGEE = 406_400
EARTH_RADIUS = 6_371
MOON_RADIUS = 1_737.4
SUN_RADIUS = 695_700
SUN_DISTANCE = 147_200_000
ECLIPTIC_LATITUDE = 3.89

SEMI_MAJOR = (PERIGEE + APOGEE) / 2
ECCENTRICITY = (APOGEE - PERIGEE) / (APOGEE + PERIGEE)


def number(value):
    return f"{value:,.0f}".replace(",", " ")


def diameter(distance):
    """Apparent diameter in arc minutes."""
    return np.degrees(2 * np.arcsin(MOON_RADIUS / distance)) * 60


def tex(*parts, size=34, color=WHITE):
    return MathTex(*parts, font_size=size, color=color)


def point(x, y):
    return np.array([x, y, 0.0])


class Film(Scene):
    def construct(self):
        self.end = 0
        self.add(astro.stars())
        self.stars = self.mobjects[0]
        for shot, seconds in (
            (self.intro, 12),
            (self.full_moon, 18),
            (self.orbit, 24),
            (self.size, 20),
            (self.shadow, 20),
            (self.illusion, 16),
        ):
            self.end += seconds
            shot()

    def until(self, before_end=0.0):
        remaining = self.end - before_end - self.renderer.time
        if remaining < -0.05:
            raise ValueError(f"shot runs {-remaining:.2f} s too long")
        if remaining > 0.05:
            self.wait(remaining)

    def leave(self):
        self.until(0.8)
        rest = [item for item in self.mobjects if item is not self.stars]
        self.play(*[FadeOut(item) for item in rest], run_time=0.8)

    def intro(self):
        disk = astro.moon(1.9).shift(UP * 0.8)
        title = label("Der Weihnachts-Supermond", 54).shift(DOWN * 2.1)
        date = label("24. Dezember 2026", 30, AMBER).shift(DOWN * 3)
        halo = Circle(1.9, color=AMBER, stroke_width=3).move_to(disk)
        self.play(FadeIn(disk, scale=0.2), run_time=3)
        self.play(Write(title), run_time=2)
        self.play(FadeIn(date, shift=UP * 0.3))
        self.play(
            halo.animate.scale(1.35).set_stroke(opacity=0),
            disk.animate.scale(1.05),
            run_time=3,
        )
        self.leave()

    def full_moon(self):
        phase = ValueTracker(np.radians(90))
        disk = always_redraw(
            lambda: astro.moon(2.3, phase=phase.get_value()).shift(RIGHT * 3.6)
        )
        sun = Dot(point(-6, 1.2), radius=0.3, color=AMBER)
        earth = astro.earth(0.32, phase=np.radians(-40), gain=1.6).move_to(
            point(-3.4, 1.2)
        )
        ring = DashedVMobject(Circle(1.3, color=MUTED).move_to(earth), num_dashes=50)

        def position():
            # Elongation 90 degrees at first quarter, 180 at full moon.
            angle = np.pi - phase.get_value()
            return earth.get_center() + 1.3 * point(-np.cos(angle), np.sin(angle))

        small = always_redraw(lambda: Dot(position(), radius=0.12, color=GREY_B))
        to_sun = Line(earth.get_center(), sun.get_center(), color=AMBER, stroke_width=2)
        to_moon = always_redraw(
            lambda: Line(earth.get_center(), position(), color=SKY, stroke_width=3)
        )
        elongation = DecimalNumber(90, num_decimal_places=0, unit=r"^\circ")
        elongation.add_updater(
            lambda item: item.set_value(180 - np.degrees(phase.get_value())).next_to(
                earth, DOWN, buff=1.4
            )
        )
        names = VGroup(
            label("Sonne", 22, AMBER).next_to(sun, DOWN),
            label("Winkel Sonne, Erde, Mond", 20, MUTED).move_to(point(-3.4, -1.3)),
            label("Erde", 22).next_to(earth, UP, buff=0.15),
        )
        self.add(disk)
        self.play(FadeIn(sun, earth, ring, small, to_sun, to_moon, elongation, names))
        self.wait()
        self.play(phase.animate.set_value(0), run_time=7, rate_func=smooth)
        heading = label("Vollmond", 44).move_to(point(-3.6, -1.5))
        when = label("24. Dezember, 2:28 Uhr MEZ", 28, AMBER).next_to(heading, DOWN)
        self.play(Write(heading), FadeIn(when, shift=UP * 0.2))
        distance = tex(rf"d = {number(FULL_MOON)}\,\text{{km}}".replace(" 7", r"\,7"))
        distance.next_to(when, DOWN, buff=0.3)
        centers = label("Erdmitte bis Mondmitte", 20, MUTED).next_to(distance, DOWN)
        self.play(Write(distance), FadeIn(centers))
        self.leave()
        elongation.clear_updaters()

    def orbit(self):
        unit = 3.0 / SEMI_MAJOR
        center = point(-2.2, -0.35)
        focus = center + RIGHT * SEMI_MAJOR * ECCENTRICITY * unit

        def radius(anomaly):
            return (
                SEMI_MAJOR
                * (1 - ECCENTRICITY**2)
                / (1 + ECCENTRICITY * np.cos(anomaly))
            )

        def on_orbit(anomaly):
            direction = point(np.cos(anomaly), np.sin(anomaly))
            return focus + radius(anomaly) * unit * direction

        heading = label("Die Mondbahn ist eine Ellipse", 36).move_to(point(0, 3.55))
        earth = astro.earth(8 * EARTH_RADIUS * unit, gain=1.5).move_to(focus)
        earth_name = label("Erde", 22).next_to(earth, DOWN, buff=0.15)
        circle = Circle(SEMI_MAJOR * unit, color=MUTED).move_to(focus)
        ellipse = ParametricFunction(on_orbit, t_range=(0, TAU), color=SKY)
        self.play(Write(heading), FadeIn(earth, earth_name), Create(circle), run_time=2)
        ghost = DashedVMobject(circle.copy().set_stroke(opacity=0.5), num_dashes=60)
        self.add(ghost)
        self.play(Transform(circle, ellipse), run_time=2)

        formula = tex(r"r(\theta)=\frac{a\,(1-e^2)}{1+e\cos\theta}", size=40)
        values = tex(r"a = 381\,524\,\text{km}\qquad e = 0{,}065", size=28)
        VGroup(formula, values).arrange(DOWN, buff=0.35).move_to(point(3.9, 1.7))
        self.play(Write(formula), FadeIn(values), run_time=2)

        mean = ValueTracker(PI)

        def anomaly():
            eccentric = mean.get_value()
            for _ in range(8):
                eccentric = mean.get_value() + ECCENTRICITY * np.sin(eccentric)
            half = eccentric / 2
            return 2 * np.arctan2(
                np.sqrt(1 + ECCENTRICITY) * np.sin(half),
                np.sqrt(1 - ECCENTRICITY) * np.cos(half),
            )

        disk = astro.moon(8 * MOON_RADIUS * unit, size=160).set_z_index(3)
        disk.add_updater(lambda item: item.move_to(on_orbit(anomaly())))
        disk.update()
        ray = always_redraw(
            lambda: Line(focus, on_orbit(anomaly()), color=AMBER, stroke_width=3)
        )
        caption = label("Abstand r", 24, MUTED).move_to(point(3.9, 0.3))
        readout = Integer(APOGEE, group_with_commas=False, font_size=60, color=AMBER)
        kilometres = label("km", 30, AMBER)

        def refresh(item):
            item.set_value(radius(anomaly())).move_to(point(3.6, -0.3))
            kilometres.next_to(item, RIGHT, aligned_edge=DOWN)

        readout.add_updater(refresh)
        refresh(readout)
        apogee = VGroup(
            Dot(on_orbit(PI), color=WHITE),
            label("Apogäum\n406 400 km", 22).next_to(on_orbit(PI), UR, buff=0.2),
        )
        perigee = VGroup(
            Dot(on_orbit(0), color=AMBER),
            label("Perigäum\n356 648 km", 22, AMBER).next_to(on_orbit(0), UL, buff=0.2),
        )
        self.play(FadeIn(ray, disk, caption, readout, kilometres, apogee))
        self.play(mean.animate.set_value(TAU), run_time=9, rate_func=linear)
        note = label(
            "24. Dezember, 9:30 Uhr MEZ:\nrund 7 Stunden nach Vollmond", 24, AMBER
        ).move_to(point(3.9, -1.7))
        self.play(FadeIn(perigee, scale=1.4), FadeIn(note))
        scale_note = label("Bahn maßstäblich, Erde und Mond 8-fach", 20, MUTED)
        self.play(FadeIn(scale_note.move_to(point(3.9, -3.3))))
        self.leave()
        for item in (disk, readout):
            item.clear_updaters()

    def size(self):
        heading = label("Fernster und nächster Vollmond 2026", 36).move_to(
            point(0, 3.5)
        )
        formula = tex(r"\delta = 2\arcsin\frac{R_{\text{Mond}}}{d}", size=40)
        formula.move_to(point(0, 2.55))
        near_radius = 1.6
        far_radius = near_radius * FULL_MOON / FARTHEST_2026
        far = astro.moon(far_radius).move_to(point(-3.6, 0))
        near = astro.moon(near_radius).move_to(point(3.6, 0))

        def data(date, distance, x, color):
            angle = f"{diameter(distance):.1f}".replace(".", "{,}")
            return (
                VGroup(
                    label(f"{date}\n{number(distance)} km", 24, color),
                    tex(rf"\delta = {angle}'", color=color),
                )
                .arrange(DOWN)
                .move_to(point(x, -2.35))
            )

        self.play(Write(heading), FadeIn(far, near))
        self.play(Write(formula))
        self.play(
            FadeIn(data("31. Mai", FARTHEST_2026, -3.6, WHITE)),
            FadeIn(data("24. Dezember", FULL_MOON, 3.6, AMBER)),
        )
        self.wait()
        outline = Circle(far_radius, color=SKY, stroke_width=5).move_to(far)
        outline.set_z_index(2)
        self.play(Create(outline))
        self.play(outline.animate.move_to(near), run_time=3)
        gain = near_radius / far_radius
        width = tex(rf"\frac{{\delta_1}}{{\delta_2}} = 1{{,}}14", size=38)
        light = tex(r"\frac{E_1}{E_2} = 1{,}14^2 \approx 1{,}30", size=38)
        VGroup(width, light).arrange(RIGHT, buff=1.6).move_to(point(0, -3.45))
        self.play(TransformFromCopy(outline, width), run_time=1.5)
        self.play(TransformFromCopy(width, light), run_time=1.5)
        verdict = label("14 % breiter,\nrund 30 % mehr Licht", 24, SKY)
        self.play(FadeIn(verdict), outline.animate.scale(gain), run_time=1.5)
        self.leave()

    def shadow(self):
        heading = label("Warum gibt es keine Mondfinsternis?", 36).move_to(
            point(0, 3.5)
        )
        sun = Circle(1.6, color=AMBER, fill_opacity=1).move_to(point(-5, 0))
        earth = astro.earth(0.8, phase=np.radians(-50), gain=1.6).move_to(point(-1, 0))
        centers = (sun.get_center(), 1.6, earth.get_center(), 0.8)

        def beyond(start, through, x=1.6):
            return start + (through - start) * (x - start[0]) / (through[0] - start[0])

        outer = list(astro.tangent_lines(*centers))
        inner = list(astro.tangent_lines(*centers, inner=True))
        apex = point(-1 + 0.8 * 4 / (1.6 - 0.8), 0)
        umbra = Polygon(
            outer[0][1], apex, outer[1][1], stroke_width=0, fill_color=SHADOW
        ).set_fill(opacity=0.85)
        penumbra = VGroup(
            *[
                Polygon(
                    near[1],
                    beyond(*near),
                    beyond(*full),
                    apex,
                    stroke_width=0,
                    fill_color=SKY,
                    fill_opacity=0.18,
                )
                for near, full in ((inner[0], outer[1]), (inner[1], outer[0]))
            ]
        )
        rays = VGroup(
            *[Line(a, apex, color=AMBER, stroke_width=2) for a, _ in outer],
            *[Line(a, beyond(a, b), color=SKY, stroke_width=1.5) for a, b in inner],
        )
        names = VGroup(
            label("Sonne", 24, AMBER).move_to(point(-5, -2.1)),
            label("Erde", 24).move_to(point(-1, -1.2)),
            label("Kernschatten", 22, "#e0795f").move_to(point(1.6, -1.3)),
            label("Halbschatten", 22, SKY).move_to(point(2.9, 1.6)),
            label("Prinzip, nicht maßstäblich", 20, MUTED).move_to(point(0, -3.4)),
        )
        self.play(Write(heading), FadeIn(sun, earth))
        self.play(Create(rays), run_time=2.5)
        for item in (umbra, penumbra):
            item.set_z_index(-1)
        self.play(FadeIn(umbra, penumbra, names))
        cut = DashedLine(point(0.6, -2.4), point(0.6, 2.4), color=WHITE)
        cut_name = label("Entfernung des Mondes", 22).next_to(cut, UP, buff=0.1)
        self.play(Create(cut), FadeIn(cut_name))
        self.wait()

        unit = 1 / 5_500
        stretch = FULL_MOON / SUN_DISTANCE
        umbra_radius = EARTH_RADIUS - (SUN_RADIUS - EARTH_RADIUS) * stretch
        penumbra_radius = EARTH_RADIUS + (SUN_RADIUS + EARTH_RADIUS) * stretch
        offset = FULL_MOON * np.sin(np.radians(ECLIPTIC_LATITUDE))
        axis = point(-2.6, -2.15)
        outer_disk = Circle(penumbra_radius * unit, stroke_width=1, color=SKY)
        outer_disk.set_fill(SKY, 0.2).move_to(axis)
        inner_disk = Circle(umbra_radius * unit, stroke_width=1, color=SHADOW)
        inner_disk.set_fill(SHADOW, 0.9).move_to(axis)
        rest = VGroup(sun, rays, names, cut, cut_name, penumbra)
        self.play(
            FadeOut(rest),
            FadeOut(earth),
            ReplacementTransform(umbra, inner_disk),
            FadeIn(outer_disk),
            run_time=1.8,
        )
        ecliptic = DashedLine(axis + LEFT * 3.5, axis + RIGHT * 5.5, color=MUTED)
        view = label(
            "Blick entlang des Schattens\nin Mondentfernung, maßstäblich", 22, MUTED
        ).move_to(point(3.8, -3.3))
        plane = label("Ebene der Erdbahn", 20, MUTED).next_to(ecliptic, UP, buff=0.1)
        plane.align_to(ecliptic, RIGHT)
        self.play(Create(ecliptic), FadeIn(view, plane))
        disk = astro.moon(MOON_RADIUS * unit, size=160).move_to(axis)
        self.play(FadeIn(disk))
        self.play(disk.animate.shift(UP * offset * unit), run_time=2.5)
        arrow = DoubleArrow(
            axis, axis + UP * offset * unit, buff=0, color=WHITE, stroke_width=3
        ).shift(RIGHT * 1.9)
        computation = VGroup(
            label("Bahnneigung rund 5°, heute 3,9° nördlich", 24),
            tex(r"d\cdot\sin 3{,}9^\circ \approx 24\,000\,\text{km}", color=AMBER),
            tex(r"r_{\text{Kern}} + r_{\text{Mond}} \approx 6\,500\,\text{km}"),
        ).arrange(DOWN, buff=0.4)
        self.play(GrowFromCenter(arrow), FadeIn(computation.move_to(point(3.2, 0.7))))
        self.leave()

    def illusion(self):
        heading = label("Am Horizont wirkt er größer", 36).move_to(point(0, 3.5))
        middle = point(-2.5, -2.3)
        radius, distance = 1.3, 4.4
        earth = astro.earth(radius).move_to(middle)
        observer = middle + UP * radius
        high = middle + UP * distance
        low = observer + RIGHT * np.sqrt(distance**2 - radius**2)
        path = Arc(distance, 0, PI / 2, arc_center=middle, color=MUTED)
        path = DashedVMobject(path, num_dashes=40)
        moons = [astro.moon(0.3, size=160).move_to(spot) for spot in (high, low)]
        sights = VGroup(
            Line(observer, high, color=AMBER, buff=0.05),
            Line(observer, low, color=SKY, buff=0.05),
        )
        formulas = VGroup(
            tex(r"\text{hoch: } d - R \approx 350\,400\,\text{km}", color=AMBER),
            tex(r"\text{tief: } \sqrt{d^2-R^2} \approx 356\,700\,\text{km}", color=SKY),
            label("Am Horizont ist er sogar\nrund 2 % kleiner.", 28),
        ).arrange(DOWN, buff=0.45)
        formulas.move_to(point(3.8, 0.8))
        note = label("nicht maßstäblich", 20, MUTED).move_to(point(3.8, -3.3))
        self.play(Write(heading), FadeIn(earth, Dot(observer), path, note))
        self.play(FadeIn(*moons), Create(sights))
        self.play(FadeIn(formulas, shift=LEFT * 0.3), run_time=1.5)
        self.wait(2.5)
        self.play(
            *[FadeOut(item) for item in self.mobjects if item is not self.stars],
            run_time=0.8,
        )

        ground = Rectangle(width=14.4, height=2, stroke_width=0)
        ground.set_fill("#0b1220", 1).move_to(point(0, -3.6))
        trees = VGroup(
            *[
                Triangle(stroke_width=0)
                .set_fill("#0b1220", 1)
                .stretch_to_fit_width(0.3)
                .stretch_to_fit_height(
                    0.45 + 0.6 * abs(np.sin(index * 2.9) * np.sin(index))
                )
                .move_to(point(-7 + index * 0.33, -2.45))
                for index in range(43)
            ]
        )
        rising = astro.moon(0.8, gain=0.95).move_to(point(-3, -1.7))
        rising.set_z_index(-2)
        above = astro.moon(0.8).move_to(point(3.5, 1.3))
        rings = [
            Circle(0.8, color=AMBER, stroke_width=4).move_to(item)
            for item in (rising, above)
        ]
        self.add(ground.set_z_index(-1), trees.set_z_index(-1))
        self.play(FadeIn(rising, above))
        self.play(Create(rings[0]))
        self.play(TransformFromCopy(rings[0], rings[1]), run_time=1.5)
        truth = label(
            "Beide Kreise sind gleich groß.\nDie Täuschung entsteht im Kopf.", 28
        ).move_to(point(-3, 1.5))
        self.play(FadeIn(truth))
        wish = label("Frohe Weihnachten", 40, AMBER).move_to(point(3.5, -1.2))
        credits = label(
            "Daten: JPL Horizons · Texturen: NASA SVS (LRO) und NASA Blue Marble",
            18,
            MUTED,
        ).move_to(point(0, -3.6))
        self.play(Write(wish), FadeIn(credits))
        self.until()
