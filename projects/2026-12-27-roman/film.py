"""All drawn scenes of the Roman film; build.py puts them between the NASA clips."""

import numpy as np

from pathlib import Path

from common import *
from detectors import DETECTORS


class Title(Narrated):
    """Laid over the opening picture by build.py."""

    def construct(self):
        title = VGroup(
            words(r"\textbf{Nancy Grace Roman}", 80), words("Space Telescope", 60)
        ).arrange(DOWN, buff=0.35)
        title.to_edge(DOWN, buff=0.7)
        self.wait(2)
        self.play(FadeIn(title, shift=0.2 * UP), run_time=1.5)
        self.wait(5)


class Namesake(Narrated):
    def construct(self):
        line = NumberLine(x_range=[1920, 2030, 10], length=11, color=CLASSICAL)
        line.shift(2.3 * DOWN)
        folder = Path(__file__).parent / "local" / "bilder"
        portrait = ImageMobject(folder / "nancy-roman-modell.jpg")
        portrait.scale_to_fit_height(3.9).shift(0.7 * UP)
        credit = words("Foto: NASA", 20, CLASSICAL).next_to(portrait, RIGHT, 0.2, DOWN)
        years = VGroup(
            *[
                words(str(y), 26, CLASSICAL).next_to(line.n2p(y), DOWN)
                for y in range(1920, 2031, 20)
            ]
        )
        life = Line(line.n2p(1925), line.n2p(2018), color=DENSITY, stroke_width=10)
        name = words(r"Nancy Grace Roman, 1925 bis 2018", 44).to_edge(UP, buff=0.3)
        with self.say(7):
            self.play(Create(line), FadeIn(years, name, portrait, credit), run_time=1.5)
            self.play(Create(life), run_time=1.5)
        hubble = Dot(line.n2p(1990), 0.14, color=NUCLEUS)
        note = words("1990: Start von Hubble", 32, NUCLEUS).next_to(hubble, UP, 0.2)
        with self.say(8):
            self.play(FadeIn(hubble, scale=3), FadeIn(note), run_time=1)


class FieldOfView(Narrated):
    """The left half stays empty for the turning telescope."""

    UNIT = 1 / 460
    SKY = np.array([3.55, -0.2, 0])

    def on_sky(self, x, y):
        return self.SKY + np.array([x, y, 0]) * self.UNIT

    def construct(self):
        moon = Circle(1865 / 2 * self.UNIT, color=CLASSICAL, stroke_width=3)
        moon.move_to(self.SKY).set_fill(CLASSICAL, 0.08)
        moon_name = words("Vollmond", 32, CLASSICAL).next_to(moon, UP, buff=0.2)
        with self.say(12):
            self.wait(1)
        with self.say(13):
            self.play(Create(moon), FadeIn(moon_name), run_time=1.4)

        hubble = Rectangle(
            width=136 * self.UNIT, height=123 * self.UNIT, color=NUCLEUS
        ).move_to(self.SKY)
        hubble.set_fill(NUCLEUS, 0.7).set_z_index(2)
        hubble_name = words("Hubble, Infrarotkamera", 32, NUCLEUS)
        hubble_name.move_to([3.55, -2.9, 0])
        pointer = Line(hubble_name.get_top(), hubble.get_bottom(), color=NUCLEUS)
        with self.say(14):
            self.play(FadeIn(hubble, scale=4), run_time=1)
            self.play(Create(pointer), FadeIn(hubble_name), run_time=0.8)

        detectors = VGroup(
            *[
                Polygon(
                    *[self.on_sky(*p) for p in corners], color=ELECTRON, stroke_width=3
                )
                .set_fill(ELECTRON, 0.28)
                .set_z_index(1)
                for corners in DETECTORS
            ]
        )
        name = words("Roman, 18 Detektoren", 36, ELECTRON).move_to([3.55, 2.9, 0])
        with self.say(15):
            self.play(FadeOut(moon_name), run_time=0.4)
            self.play(
                LaggedStart(*[FadeIn(d, scale=0.6) for d in detectors], lag_ratio=0.12),
                FadeIn(name),
                run_time=3,
            )
        ratio = words("rund 200-mal so viel Himmel wie Hubble", 36)
        with self.say(16):
            self.play(FadeIn(ratio.move_to([3.55, -3.5, 0])), run_time=0.8)


class Orbit(Narrated):
    def construct(self):
        sun_at = np.array([-4.5, -1.2, 0])
        angle = ValueTracker(0.0)

        def toward(radius):
            a = angle.get_value()
            return sun_at + radius * np.array([np.cos(a), np.sin(a), 0])

        sun = Dot(sun_at, 0.55, color=DENSITY)
        path = DashedVMobject(
            Arc(6.2, -0.15, 0.95, arc_center=sun_at, color=CLASSICAL), 40
        )
        earth = always_redraw(lambda: Dot(toward(6.2), 0.22, color=ELECTRON))
        l2 = always_redraw(lambda: Cross(scale_factor=0.09).move_to(toward(8.2)))
        ray = always_redraw(
            lambda: DashedLine(sun_at, toward(8.2), color=CLASSICAL, stroke_width=2)
        )
        names = always_redraw(
            lambda: VGroup(
                words("Erde", 30, ELECTRON).next_to(toward(6.2), DOWN, 0.35),
                words("L2", 34).next_to(toward(8.2), DOWN, 0.35),
            )
        )
        sun_name = words("Sonne", 30, DENSITY).next_to(sun, DOWN)
        scale = words("nicht maßstäblich", 26, CLASSICAL).to_corner(UR)
        with self.say(22):
            self.play(FadeIn(sun, sun_name, scale), Create(path), run_time=1.5)
            self.play(FadeIn(earth, ray, l2, names), run_time=1)
        with self.say(23):
            self.play(angle.animate.set_value(0.4), run_time=4, rate_func=linear)

        def craft():
            a = angle.get_value()
            out = np.array([np.cos(a), np.sin(a), 0])
            side = np.array([-np.sin(a), np.cos(a), 0])
            t = clock.get_value()
            return Dot(
                toward(8.2) + 0.35 * np.cos(t) * out + 0.8 * np.sin(t) * side,
                0.11,
                color=NUCLEUS,
            )

        clock = ValueTracker(0)
        halo = always_redraw(craft)
        with self.say(24):
            self.add(halo, TracedPath(halo.get_center, stroke_color=NUCLEUS))
            self.play(clock.animate.set_value(TAU), run_time=6, rate_func=linear)


def stars(x, y):
    one = np.exp(-((x + 0.7) ** 2 + (y - 0.2) ** 2) / 0.5)
    two = 0.7 * np.exp(-((x - 0.9) ** 2 + (y + 0.5) ** 2) / 0.5)
    return one + two


def sampled(step, pixel, half=3.0):
    """Light collected by pixels of width pixel, placed every step."""
    starts = np.arange(-half, half - 1e-9, step)
    inner = (np.arange(8) + 0.5) / 8 * pixel
    return np.array(
        [
            [stars(*np.meshgrid(x + inner, y + inner)).mean() for x in starts]
            for y in starts
        ]
    )


def mosaic(values, centre, width=3.8):
    n = len(values)
    cell = width / n
    group = VGroup()
    for row in range(n):
        for col in range(n):
            square = Square(cell, stroke_width=0)
            square.move_to(
                centre + np.array([col - n / 2 + 0.5, row - n / 2 + 0.5, 0]) * cell
            )
            level = min(values[row, col] / values.max(), 1)
            square.set_fill(
                interpolate_color(ManimColor(BACKGROUND), ManimColor(TEXT), level), 1
            )
            group.add(square)
    return group


class Dither(Narrated):
    def construct(self):
        left, right = np.array([-3.4, 0.2, 0]), np.array([3.4, 0.2, 0])
        truth = mosaic(sampled(0.1, 0.1), left)
        with self.say(25):
            label = words("das Licht am Detektor", 30).move_to(left + 2.4 * DOWN)
            self.play(FadeIn(truth, label), run_time=1)

        coarse = mosaic(sampled(1.0, 1.0), right)
        single = words("eine Aufnahme", 30).move_to(right + 2.4 * DOWN)
        with self.say(26):
            self.play(FadeIn(coarse, single), run_time=1)

        grid = VGroup(
            *[
                Square(3.8 / 6, stroke_color=NUCLEUS, stroke_width=2).move_to(
                    left + np.array([c - 2.5, r - 2.5, 0]) * 3.8 / 6
                )
                for r in range(6)
                for c in range(6)
            ]
        )
        half = 3.8 / 12
        with self.say(27):
            self.play(Create(grid), run_time=1)
            for move in (RIGHT, UP, LEFT, DOWN):
                self.play(grid.animate.shift(half * move), run_time=0.8)

        fine = mosaic(sampled(0.5, 1.0), right)
        many = words("vier Aufnahmen kombiniert", 30).move_to(right + 2.4 * DOWN)
        with self.say(28):
            self.play(
                FadeOut(coarse, single), FadeIn(fine, many), FadeOut(grid), run_time=2
            )


class Microlensing(Narrated):
    def construct(self):
        source_at = np.array([-3.5, 0.3, 0])
        axes = Axes(
            x_range=[-3, 3], y_range=[0.8, 3.6], x_length=6, y_length=4, tips=False
        ).move_to([3.2, 0, 0])
        labels = VGroup(
            words("Zeit", 28).next_to(axes, DOWN),
            words("Helligkeit", 28).next_to(axes, UP),
        )

        def brightness(t):
            u = np.hypot(0.35, t)
            planet = 0.55 * np.exp(-(((t - 0.8) / 0.09) ** 2))
            return (u**2 + 2) / (u * np.sqrt(u**2 + 4)) + planet

        t = ValueTracker(-3)
        source = always_redraw(
            lambda: Dot(
                source_at, 0.2 * np.sqrt(brightness(t.get_value())), color=DENSITY
            )
        )
        lens = always_redraw(
            lambda: VGroup(
                Dot(
                    source_at + np.array([t.get_value(), -0.45, 0]), 0.16, color=NUCLEUS
                ),
                Dot(
                    source_at + np.array([t.get_value() - 0.45, -0.8, 0]),
                    0.07,
                    color=ELECTRON,
                ),
            )
        )
        curve = always_redraw(
            lambda: axes.plot(
                brightness,
                x_range=[-3, max(t.get_value(), -2.99), 0.02],
                color=DENSITY,
                use_smoothing=False,
            )
        )
        key = words(
            r"ferner Stern (gelb), Vordergrundstern (rot), Planet (blau)", 28
        ).to_edge(DOWN, buff=0.5)
        hint = words("schematisch", 26, CLASSICAL).to_corner(UR)
        with self.say(32):
            self.add(curve)
            self.play(FadeIn(source, lens, axes, labels, key, hint), run_time=1)
        with self.say(33):
            self.play(t.animate.set_value(3), run_time=7, rate_func=linear)


class Supernova(Narrated):
    def construct(self):
        observer = Dot([-5.5, 0, 0], 0.18, color=ELECTRON)
        near = Dot([-2, 0, 0], 0.24, color=DENSITY)
        far = Dot([3.5, 0, 0], 0.24, color=DENSITY)
        here = words("wir", 30, ELECTRON).next_to(observer, DOWN)
        with self.say(34):
            self.play(FadeIn(observer, here, near, far, scale=2), run_time=1.5)
        with self.say(35):
            self.play(
                far.animate.set_opacity(0.25).set_color(NUCLEUS),
                near.animate.set_color(DENSITY),
                run_time=2,
            )
            arrows = VGroup(
                Arrow(observer.get_center(), near.get_center(), buff=0.3),
                Arrow(near.get_center(), far.get_center(), buff=0.3, color=NUCLEUS),
            )
            self.play(*[GrowArrow(a) for a in arrows], run_time=1.5)
        formula = MathTex(r"F = \frac{L}{4\pi d_L^2}", font_size=72).to_edge(UP, buff=1)
        meaning = words(r"$d_L$: Leuchtkraftentfernung", 30, CLASSICAL)
        meaning.next_to(formula, DOWN, buff=0.35)
        with self.say(36):
            self.play(Write(formula), FadeIn(meaning), run_time=1.5)


class WeakLensing(Narrated):
    def construct(self):
        rng = np.random.default_rng(7)
        spots = [
            np.array([x, y, 0]) + rng.normal(0, 0.15, 3) * [1, 1, 0]
            for x in np.arange(-6, 6.1, 1.5)
            for y in np.arange(-3, 3.1, 1.2)
            if np.hypot(x, y) > 0.9
        ]
        angles = rng.uniform(0, PI, len(spots))
        galaxies = VGroup(
            *[
                Ellipse(0.42, 0.28, color=ELECTRON).rotate(a).move_to(p)
                for p, a in zip(spots, angles)
            ]
        )
        bent = VGroup()
        for p in spots:
            stretch = 0.5 + 0.9 / (1 + np.dot(p, p) / 6)
            around = np.arctan2(p[1], p[0]) + PI / 2
            shape = Ellipse(0.42 * stretch * 1.2, 0.22, color=ELECTRON)
            bent.add(shape.rotate(around).move_to(p))
        with self.say(37):
            self.play(LaggedStart(*[FadeIn(g) for g in galaxies]), run_time=2)
        mass = VGroup(
            *[Circle(r, stroke_width=0).set_fill(PHASE_MINUS, 0.12) for r in (0.4, 0.8)]
        )
        note = words("stark übertrieben", 26, CLASSICAL).to_corner(UR)
        with self.say(38):
            self.play(FadeIn(mass, note), run_time=1)
            self.play(Transform(galaxies, bent), run_time=3)


class End(Narrated):
    """Laid over the closing picture by build.py, which also speaks its line."""

    def construct(self):
        numbers = VGroup(
            words(r"\textbf{5 Jahre Hauptmission}", 48),
            words(r"\textbf{bis zu 20 Petabyte Daten}", 48, ELECTRON),
            words(r"\textbf{offen für alle}", 48, DENSITY),
        ).arrange(DOWN, buff=0.6)
        self.wait(voice.start_of(41, [39, 40, 41]))
        for row in numbers:
            self.play(FadeIn(row, shift=0.2 * UP), run_time=1)
        self.wait(3.5)


def table(rows, columns, size, top, step):
    """Left-aligned columns; the first column is coloured."""
    cells = VGroup()
    for number, row in enumerate(rows):
        for index, (content, x) in enumerate(zip(row, columns)):
            cell = words(content, size, ELECTRON if index == 0 else TEXT)
            cells.add(cell.move_to((top - step * number) * UP + x * RIGHT, LEFT))
    return cells


class Facts(Narrated):
    def construct(self):
        rows = [
            ("Start", "30.08.2026, Falcon Heavy, Kennedy Space Center"),
            ("Am L2", "seit 08.12.2026, rund 1,5 Millionen km entfernt"),
            ("Spiegel", "2,4 m Durchmesser"),
            ("Kamera", "18 Detektoren, rund 300 Megapixel"),
            ("Sichtfeld", r"0,281 Quadratgrad, rund 200-mal Hubble (WFC3/IR)"),
            ("Instrumente", "Weitfeldkamera und Koronograf"),
            ("Mission", r"5 Jahre Hauptmission, bis zu 20 Petabyte Daten"),
            ("Erste Bilder", "07.12.2026"),
        ]
        title = words("Die wichtigsten Daten", 48).to_edge(UP, buff=0.3)
        self.play(FadeIn(title), FadeIn(table(rows, (-6, -2.8), 32, 2.3, 0.75)))
        self.wait(8)


class Sources(Narrated):
    def construct(self):
        rows = [
            ("Was", "Typ", "Wo"),
            ("Start, Trennung", "Video", "youtube.com/watch?v=9wq3VHsL\\_bE (NASA)"),
            ("Drehung, Zusammenbau", "Animation", "svs.gsfc.nasa.gov/14971 und /14970"),
            ("Teleskop", "3D-Modell", "science.nasa.gov/3d-resources"),
            ("Erde", "Karte", "science.nasa.gov, Blue Marble"),
            ("Carina, Milchstraße", "Fotos", "science.nasa.gov, STScI, Caltech/IPAC"),
            ("Detektoren", "Daten", "github.com/spacetelescope/pysiaf"),
            ("Ankunft am L2", "Artikel", "science.nasa.gov/blogs/roman"),
            ("Nancy Grace Roman", "Artikel", "science.nasa.gov/people/nancy-roman"),
            (
                "Zahlen",
                "Datenblätter",
                "roman-docs.stsci.edu, hst-docs.stsci.edu, esa.int",
            ),
        ]
        title = words("Quellen", 48).to_edge(UP, buff=0.3)
        date = words("alle abgerufen am 27.12.2026", 24, CLASSICAL)
        date.next_to(title, DOWN, buff=0.15)
        cells = table(rows, (-6.6, -2.4, 0), 24, 2.0, 0.56)
        line = Line(6.7 * LEFT, 6.7 * RIGHT, color=CLASSICAL, stroke_width=2)
        self.play(FadeIn(title, date, cells), Create(line.shift(1.72 * UP)))
        self.wait(10)
