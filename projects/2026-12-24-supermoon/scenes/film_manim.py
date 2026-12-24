"""Christmas supermoon 2026 in pure Manim. Distances in km, see ../sources.md."""

import numpy as np
import style
from manim import *
from style import ACCENT, BOLD, EARTH, INK, MOON, MUTED, SMALL, SUN, THIN, text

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


def thousands(value):
    return f"{value:,.0f}".replace(",", r"\,")


def point(x, y):
    return np.array([x, y, 0.0])


def formula(*parts, size=44):
    return MathTex(*parts, font_size=size, color=INK)


class Film(Scene):
    def construct(self):
        self.camera.background_color = style.BACKGROUND
        self.sun = style.body(0.7, SUN).move_to(point(-5.6, 0))
        self.earth = style.body(0.35, EARTH)
        self.moon = style.body(0.18, MOON)
        for chapter, end in (
            (self.opening, 12),
            (self.full_moon, 30),
            (self.ellipse, 54),
            (self.apparent_size, 74),
            (self.shadow, 94),
            (self.illusion, 110),
        ):
            chapter(end)
            self.until(end)

    def until(self, end):
        remaining = end - self.renderer.time
        if remaining < -0.05:
            raise ValueError(f"chapter runs {-remaining:.2f} s past {end} s")
        if remaining > 0.02:
            self.wait(remaining)

    def opening(self, end):
        angle = ValueTracker(0.4)

        def place():
            t = angle.get_value()
            return 2.6 * point(np.cos(t), np.sin(t))

        self.orbit = Circle(2.6, color=MUTED, stroke_width=THIN)
        self.moon.move_to(place())
        self.angle = angle
        self.play(GrowFromCenter(self.earth), run_time=1)
        self.play(Create(self.orbit), FadeIn(self.moon), run_time=2)
        title = text(r"Der Weihnachts-Supermond", 48).move_to(point(0, -3.15))
        date = text(r"24. Dezember 2026", SMALL, SUN).next_to(title, DOWN, buff=0.15)
        self.moon.add_updater(lambda item: item.move_to(place()))
        self.play(Write(title), angle.animate.set_value(2.0), run_time=3)
        self.play(FadeIn(date), angle.animate.set_value(3.2), run_time=2)
        self.play(angle.animate.set_value(1.5 * PI), run_time=2.5)
        self.play(FadeOut(title, date), run_time=0.8)

    def full_moon(self, end):
        angle = self.angle
        portrait = point(4.9, 0.3)
        self.play(FadeIn(self.sun, shift=RIGHT * 0.5), run_time=1)

        angle.set_value(-PI / 2)

        def phase():
            return -angle.get_value()

        big = always_redraw(lambda: style.moon(1.6, phase()).move_to(portrait))
        to_sun = Line(ORIGIN, self.sun.get_center(), color=SUN, stroke_width=THIN)
        to_moon = always_redraw(
            lambda: Line(ORIGIN, self.moon.get_center(), color=MOON, stroke_width=THIN)
        )
        # The angle Sun-Earth-Moon opens from the Sun direction to the moon.
        arc = always_redraw(
            lambda: Arc(0.8, PI, PI - phase() + 1e-3, color=ACCENT, stroke_width=BOLD)
        )
        value = always_redraw(
            lambda: formula(rf"{np.degrees(PI - phase()):.0f}^\circ")
            .set_color(ACCENT)
            .move_to(point(0, 1.4))
        )
        self.add(to_sun, to_moon, self.earth, self.sun)
        self.play(
            Create(to_sun),
            FadeIn(to_moon, arc, value),
            TransformFromCopy(self.moon, big),
            run_time=1.5,
        )
        self.add(big)
        self.play(angle.animate.set_value(0), run_time=7, rate_func=smooth)
        when = text(r"Vollmond: 24. Dezember, 2:28 Uhr MEZ", color=INK)
        when.move_to(point(0, -3.3))
        self.play(Write(when), run_time=1.5)
        self.wait(5.5)
        for item in (big, to_moon, arc, value, self.moon):
            item.clear_updaters()
        self.play(
            FadeOut(to_sun, to_moon, arc, value, when),
            FadeOut(self.sun, shift=LEFT),
            ReplacementTransform(big, self.moon.copy().set_opacity(0)),
            run_time=1.2,
        )

    def ellipse(self, end):
        width = 3.2
        eccentricity = ValueTracker(0.0)
        angle = ValueTracker(0.0)

        def focus(side):
            return RIGHT * side * width * eccentricity.get_value()

        def place():
            height = width * np.sqrt(1 - eccentricity.get_value() ** 2)
            t = angle.get_value()
            return point(width * np.cos(t), height * np.sin(t))

        def outline():
            height = width * np.sqrt(1 - eccentricity.get_value() ** 2)
            return Ellipse(2 * width, 2 * height, color=MUTED, stroke_width=THIN)

        self.play(Transform(self.orbit, outline()), self.moon.animate.move_to(place()))
        self.remove(self.orbit)
        path = always_redraw(outline)
        self.add(path, self.earth, self.moon)
        self.earth.add_updater(lambda item: item.move_to(focus(1)))
        self.moon.add_updater(lambda item: item.move_to(place()))
        other = always_redraw(lambda: Dot(focus(-1), radius=0.07, color=MUTED))
        self.add(other)
        exaggerated = text(r"Ellipse stark überzeichnet", SMALL, MUTED).to_edge(UP)
        self.play(
            eccentricity.animate.set_value(0.6),
            angle.animate.set_value(0.9),
            FadeIn(exaggerated),
            run_time=2.5,
        )
        ray = always_redraw(
            lambda: Line(focus(1), place(), color=SUN, stroke_width=BOLD)
        )
        second = always_redraw(
            lambda: Line(focus(-1), place(), color=ACCENT, stroke_width=BOLD)
        )
        start = point(-width, -3.15)

        def part(source, offset, color):
            begin = start + RIGHT * offset
            length = np.linalg.norm(place() - source)
            return Line(begin, begin + RIGHT * length, color=color, stroke_width=BOLD)

        first_bar = always_redraw(lambda: part(focus(1), 0, SUN))
        second_bar = always_redraw(
            lambda: part(focus(-1), np.linalg.norm(place() - focus(1)), ACCENT)
        )
        total = formula(r"r_1 + r_2 = 2a").move_to(point(0, -3.6))
        self.play(Create(ray), Create(second), run_time=1)
        self.play(
            TransformFromCopy(ray, first_bar),
            TransformFromCopy(second, second_bar),
            run_time=1.5,
        )
        self.add(first_bar, second_bar)
        self.play(Write(total), angle.animate.set_value(2.6), run_time=2.5)
        self.play(angle.animate.set_value(5.2), run_time=3)
        self.play(FadeOut(first_bar, second_bar, total, second), run_time=0.8)
        real = text(r"Die wirkliche Mondbahn: fast ein Kreis", SMALL, MUTED)
        self.play(
            eccentricity.animate.set_value(ECCENTRICITY),
            angle.animate.set_value(TAU),
            ReplacementTransform(exaggerated, real.to_edge(UP)),
            run_time=3,
        )
        perigee = VGroup(
            text(r"Perigäum", SMALL, SUN),
            formula(rf"{thousands(PERIGEE)}\,\text{{km}}", size=34),
        ).arrange(DOWN, buff=0.15)
        perigee.next_to(point(width, 0), RIGHT, buff=0.35)
        apogee = VGroup(
            text(r"Apogäum", SMALL, MUTED),
            formula(rf"{thousands(APOGEE)}\,\text{{km}}", size=34),
        ).arrange(DOWN, buff=0.15)
        apogee.next_to(point(-width, 0), LEFT, buff=0.35)
        time = text(r"erreicht um 9:30 Uhr MEZ, 7 Stunden nach Vollmond", SMALL)
        self.play(FadeIn(perigee, apogee), Write(time.move_to(point(0, -3.5))))
        self.wait(1.5)
        self.play(FadeOut(perigee, apogee, time, real, other, path), run_time=0.8)
        for item in (self.earth, self.moon, ray):
            item.clear_updaters()
        self.ray = ray

    def apparent_size(self, end):
        unit = 10.5 / APOGEE
        eye = point(-5.5, -0.3)
        distance = ValueTracker(PERIGEE)
        radius = MOON_RADIUS * 40 * unit
        ray, earth, moon = self.ray, self.earth, self.moon

        def center():
            return eye + RIGHT * distance.get_value() * unit

        def half_angle():
            return np.arcsin(radius / (distance.get_value() * unit))

        def touch(side):
            length = distance.get_value() * unit * np.cos(half_angle())
            return eye + length * point(
                np.cos(half_angle()), side * np.sin(half_angle())
            )

        self.play(
            Transform(ray, Line(eye, center(), color=SUN, stroke_width=BOLD)),
            earth.animate.scale(0.6).move_to(eye),
            moon.animate.scale_to_fit_height(2 * radius).move_to(center()),
            run_time=1.5,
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
        delta = text(r"$\delta$", color=ACCENT).move_to(eye + point(2.5, 0.85))
        self.play(Create(sights), Create(arc), FadeIn(delta), run_time=1.2)
        side = always_redraw(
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
        name_radius.add_updater(lambda item: item.next_to(side, RIGHT, buff=0.1))
        name_distance = text(r"$d$", color=SUN)
        name_distance.add_updater(lambda item: item.next_to(ray, DOWN, buff=0.15))
        self.play(Create(side), FadeIn(square, name_radius, name_distance))
        sine = formula(
            r"\sin\frac{\delta}{2}", "=", r"{R", r"\over", r"d}", size=48
        ).move_to(point(0, 2.7))
        sine[2].set_color(ACCENT)
        sine[4].set_color(SUN)
        self.play(
            TransformFromCopy(delta, sine[0]),
            TransformFromCopy(name_radius, sine[2]),
            TransformFromCopy(name_distance, sine[4]),
            FadeIn(sine[1], sine[3]),
            run_time=1.8,
        )

        def readout():
            d = distance.get_value()
            minutes = np.degrees(2 * np.arcsin(MOON_RADIUS / d)) * 60
            size = f"{minutes:.1f}".replace(".", "{,}")
            line = formula(
                rf"d = {thousands(d)}\,\text{{km}}",
                rf"\qquad\delta = {size}'",
                size=40,
            ).move_to(point(0, -2.7))
            line[0].set_color(SUN)
            line[1].set_color(ACCENT)
            return line

        values = always_redraw(readout)
        warning = text(r"Mondradius stark vergrößert", SMALL, MUTED).to_edge(DOWN)
        self.play(FadeIn(values, warning), run_time=0.5)
        self.play(distance.animate.set_value(FARTHEST_2026), run_time=2)
        self.wait(0.5)
        self.play(distance.animate.set_value(PERIGEE), run_time=2)

        for item in (moon, ray, side, square, arc, values, *sights):
            item.clear_updaters()
        name_radius.clear_updaters()
        name_distance.clear_updaters()
        big = 1.7
        small = big * FULL_MOON / FARTHEST_2026
        near = style.body(big, MOON).move_to(point(3, 0))
        far = style.body(small, MOON).move_to(point(-3, 0))
        diagram = VGroup(*sights, arc, delta, side, square, name_radius)
        self.play(
            FadeOut(diagram, name_distance, ray, values, warning, earth, sine),
            Transform(moon, near),
            TransformFromCopy(moon, far),
            run_time=1.5,
        )
        dates = VGroup(
            text(rf"31. Mai: ${thousands(FARTHEST_2026)}$ km", SMALL).move_to(
                point(-3, -2.4)
            ),
            text(rf"24. Dezember: ${thousands(FULL_MOON)}$ km", SMALL, SUN).move_to(
                point(3, -2.4)
            ),
        )
        self.play(FadeIn(dates), run_time=0.6)
        ring = Annulus(small, big, color=ACCENT, fill_opacity=1).move_to(ORIGIN)
        self.play(
            moon.animate.move_to(ORIGIN),
            far.animate.move_to(ORIGIN).set_color(MUTED),
            FadeOut(dates),
            run_time=1.5,
        )
        self.bring_to_front(far)
        self.play(FadeIn(ring), run_time=0.8)
        wider = formula(r"\text{Durchmesser: }", r"1{,}14").move_to(point(0, 2.7))
        light = formula(r"\text{Fläche: }", r"1{,}14^2 \approx 1{,}30")
        light[1].set_color(ACCENT)
        light.move_to(point(0, -2.7))
        self.play(Write(wider), run_time=1)
        self.play(TransformFromCopy(wider[1], light[1]), FadeIn(light[0]), run_time=1.2)
        more = text(r"rund 30 \% mehr Licht", SMALL, ACCENT)
        self.play(FadeIn(more.next_to(light, DOWN)), run_time=0.6)
        self.wait(0.8)
        self.play(FadeOut(ring, far, wider, light, more), run_time=0.6)

    def shadow(self, end):
        sun_center, earth_center = point(-5, 0), point(-1, 0)
        sun_radius, earth_radius = 1.5, 0.75
        sun = style.body(sun_radius, SUN).move_to(sun_center)
        earth = style.body(earth_radius, EARTH).move_to(earth_center)
        earth.set_z_index(1)
        orbit_distance = 2.2
        moon = style.body(0.25, MOON).move_to(point(orbit_distance - 1, 0))
        self.moon.set_z_index(2)
        self.play(
            FadeIn(sun, shift=RIGHT),
            FadeIn(earth),
            Transform(self.moon, moon),
            run_time=1.2,
        )

        def tangents(inner):
            sign = 1 if inner else -1
            cosine = (sun_radius + sign * earth_radius) / 4
            sine = np.sqrt(1 - cosine**2)
            for side in (1, -1):
                normal = point(cosine, side * sine)
                yield (
                    sun_center + sun_radius * normal,
                    earth_center - sign * earth_radius * normal,
                )

        def extend(start, through, x):
            return start + (through - start) * (x - start[0]) / (through[0] - start[0])

        outer = list(tangents(False))
        inner = list(tangents(True))
        apex = point(3, 0)
        outer_rays = VGroup(
            *[Line(a, apex, color=SUN, stroke_width=THIN) for a, _ in outer]
        )
        inner_rays = VGroup(
            *[
                Line(a, extend(a, b, 1.6), color=MUTED, stroke_width=THIN)
                for a, b in inner
            ]
        )
        umbra = Polygon(outer[0][1], apex, outer[1][1], stroke_width=0)
        umbra.set_fill(ACCENT, 0.7)
        penumbra = VGroup(
            *[
                Polygon(a[1], extend(*a, 1.6), extend(*b, 1.6), stroke_width=0)
                for a, b in ((inner[0], outer[1]), (inner[1], outer[0]))
            ]
        ).set_fill(MUTED, 0.35)
        question = text(r"Warum verfinstert die Erde den Mond nicht?")
        self.play(Write(question.to_edge(UP)), Create(outer_rays), run_time=1.5)
        core = text(r"Kernschatten", SMALL, ACCENT).move_to(point(3.2, -0.6))
        self.play(FadeIn(umbra, core))
        self.play(Create(inner_rays), run_time=1.2)
        half = text(r"Halbschatten", SMALL, MUTED).move_to(point(3, 2.2))
        schematic = text(r"nicht maßstäblich", SMALL, MUTED).to_edge(DOWN)
        self.play(FadeIn(penumbra, half, schematic))
        self.wait(1.5)

        unit = 1 / 5_500
        stretch = FULL_MOON / SUN_DISTANCE
        umbra_radius = EARTH_RADIUS - (SUN_RADIUS - EARTH_RADIUS) * stretch
        penumbra_radius = EARTH_RADIUS + (SUN_RADIUS + EARTH_RADIUS) * stretch
        offset = FULL_MOON * np.sin(np.radians(ECLIPTIC_LATITUDE))
        axis = point(-4, -2.1)
        wide = Circle(penumbra_radius * unit, color=MUTED, stroke_width=THIN)
        wide.set_fill(MUTED, 0.35).move_to(axis)
        dark = Circle(umbra_radius * unit, color=ACCENT, stroke_width=THIN)
        dark.set_fill(ACCENT, 0.7).move_to(axis)
        disk = style.body(MOON_RADIUS * unit, MOON).move_to(axis)
        view = text(r"Blick entlang des Schattens, maßstäblich", SMALL, MUTED)
        view.move_to(point(-3.6, -3.75))
        self.play(
            FadeOut(sun, shift=LEFT),
            FadeOut(outer_rays, inner_rays, core, half, schematic, question),
            FadeOut(earth),
            ReplacementTransform(umbra, dark),
            ReplacementTransform(penumbra, wide),
            Transform(self.moon, disk),
            FadeIn(view),
            run_time=2,
        )

        corner = point(-0.5, -1.2)
        foot = corner + RIGHT * 5.5
        tilt = np.radians(15)
        tip = foot + UP * 5.5 * np.tan(tilt)
        base = Line(corner, foot, color=MUTED, stroke_width=THIN)
        slope = Line(corner, tip, color=SUN, stroke_width=BOLD)
        height = Line(foot, tip, color=ACCENT, stroke_width=BOLD)
        angle = Arc(1.6, 0, tilt, arc_center=corner, color=INK, stroke_width=THIN)
        names = VGroup(
            text(r"$d$", color=SUN).next_to(slope.get_center(), UP, buff=0.25),
            text(r"$\beta = 3{,}9^\circ$", SMALL).next_to(angle, RIGHT, buff=0.15),
            text(r"$h$", color=ACCENT).next_to(height, RIGHT),
        )
        names[1].shift(DOWN * 0.3)
        exaggerated = text(r"Winkel überzeichnet", SMALL, MUTED)
        exaggerated.next_to(base, DOWN, buff=0.45)
        self.play(Create(base), Create(slope), Create(angle), run_time=1.2)
        self.play(Create(height), FadeIn(names, exaggerated))
        law = formula(r"h", "=", r"d", r"\cdot", r"\sin\beta").move_to(point(2.5, 2.3))
        law[0].set_color(ACCENT)
        law[2].set_color(SUN)
        self.play(
            TransformFromCopy(names[2], law[0]),
            TransformFromCopy(names[0], law[2]),
            TransformFromCopy(names[1], law[4]),
            FadeIn(law[1], law[3]),
            run_time=1.5,
        )
        result = formula(r"h \approx 24\,000\,\text{km}").set_color(ACCENT)
        result.move_to(law)
        self.play(ReplacementTransform(law, result))
        arrow = Line(axis, axis + UP * offset * unit, color=ACCENT, stroke_width=BOLD)
        self.play(
            TransformFromCopy(height, arrow),
            self.moon.animate.shift(UP * offset * unit),
            run_time=2,
        )
        need = formula(r"\text{Finsternis erst unter } 6\,500\,\text{km}", size=36)
        self.play(FadeIn(need.next_to(result, DOWN, buff=0.35)))
        self.wait(1.3)
        self.play(
            FadeOut(base, slope, height, angle, names, exaggerated),
            FadeOut(result, need, arrow, wide, dark, view),
            run_time=0.8,
        )

    def illusion(self, end):
        middle = point(-3.5, -2.4)
        radius, orbit = 1.2, 4.6
        earth = style.body(radius, EARTH).move_to(middle)
        observer = middle + UP * radius
        high = middle + UP * orbit
        low = observer + RIGHT * np.sqrt(orbit**2 - radius**2)
        path = Arc(orbit, 0, PI / 2, arc_center=middle, color=MUTED)
        path.set_stroke(width=THIN)
        above = style.body(0.3, MOON).move_to(high)
        below = style.body(0.3, MOON).move_to(low)
        here = Dot(observer, color=INK)
        self.play(
            FadeIn(earth, here),
            Create(path),
            Transform(self.moon, above),
            run_time=1.2,
        )
        self.play(TransformFromCopy(self.moon, below), run_time=1)
        up = Line(observer, high, color=SUN, stroke_width=BOLD, buff=0.3)
        side = Line(observer, low, color=ACCENT, stroke_width=BOLD, buff=0.3)
        first = formula(r"d - R \approx 350\,400\,\text{km}", size=40)
        first.set_color(SUN).move_to(point(3.6, 1.4))
        second = formula(r"\sqrt{d^2 - R^2} \approx 356\,700\,\text{km}", size=40)
        second.set_color(ACCENT).move_to(point(3.6, 0.2))
        self.play(Create(up), TransformFromCopy(up, first), run_time=1.3)
        self.play(Create(side), TransformFromCopy(side, second), run_time=1.3)
        verdict = text(r"Am Horizont ist er sogar weiter weg.")
        schematic = text(r"nicht maßstäblich", SMALL, MUTED).to_edge(DOWN)
        self.play(Write(verdict.move_to(point(4.3, -2.4))), FadeIn(schematic))
        self.wait(1.2)

        horizon = Line(point(-7.2, -2), point(7.2, -2), color=MUTED, stroke_width=THIN)
        rising = style.body(0.8, MOON).move_to(point(-3.5, -1))
        risen = style.body(0.8, MOON).move_to(point(2.5, 2.2))
        self.play(
            FadeOut(earth, here, path, up, side, first, second, verdict, schematic),
            Transform(below, rising),
            Transform(self.moon, risen),
            Create(horizon),
            run_time=1.5,
        )
        rings = [
            Circle(0.95, color=ACCENT, stroke_width=BOLD).move_to(item)
            for item in (rising, risen)
        ]
        self.play(Create(rings[0]), run_time=0.8)
        self.play(TransformFromCopy(rings[0], rings[1]), run_time=1.2)
        truth = text(r"Gleich groß. Die Täuschung entsteht im Kopf.")
        self.play(Write(truth.move_to(point(0, 0.4))), run_time=1.2)
        wish = text(r"Frohe Weihnachten", 48, SUN).move_to(point(0, -2.7))
        credit = text(r"Daten: NASA JPL Horizons", SMALL, MUTED).to_edge(DOWN)
        self.play(Write(wish), FadeIn(credit), run_time=1.2)
