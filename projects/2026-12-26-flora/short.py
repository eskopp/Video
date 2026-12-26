"""Vertical cut of the film for Shorts and Reels, under one minute."""

from itertools import zip_longest

import numpy as np
import pandas as pd
from manim import (
    DOWN,
    LEFT,
    UP,
    FadeIn,
    FadeOut,
    Group,
    ImageMobject,
    Integer,
    LaggedStart,
    Rectangle,
    RoundedRectangle,
    Dot,
    UpdateFromAlphaFunc,
    UpdateFromFunc,
    ValueTracker,
    VGroup,
    config,
    linear,
    smooth,
)

from chapters.c2_journey import backing, lines
from common import DataScene, german_date, month, photo
from geo import View, distance_km
from paths import DOWNLOADS, LOCAL
from style import BACKGROUND, LATIN, MUTED, PLANT, PLANT_NEW, TEXT
from text import tex

config.frame_width, config.frame_height = 9.0, 16.0

MAP_Y = 2.5
CARD_Y, CARD_HEIGHT = -2.2, 5.6


def station_view(station):
    geo = station.rows.dropna(subset=["lat", "lon"])
    low = geo[["lon", "lat"]].quantile(0.02)
    high = geo[["lon", "lat"]].quantile(0.98)
    across = distance_km(low.lon, station.lat, high.lon, station.lat)
    along = distance_km(station.lon, low.lat, station.lon, high.lat)
    width = max(600, across * 1.4, along * 3.2)
    return View(station.lon, station.lat, width, shift_y=MAP_Y)


def card(row, x):
    picture = photo(row, CARD_HEIGHT).move_to([x, CARD_Y, 0])
    width = picture.width - 0.2
    name = lines(row.name.replace(" (Artengruppe)", ""), 44, TEXT, width)
    latin = lines(row.scientific, 40, LATIN, width, italic=True)
    words = VGroup(name, latin).arrange(DOWN, buff=0.14)
    words.move_to(picture).align_to(picture, DOWN).shift(0.2 * UP)
    return Group(picture, backing(words), words)


class Short(DataScene):
    def construct(self):
        self.load()
        self.hook()
        self.journey()
        self.once()
        self.outro()

    def clear_all(self, run_time=0.5):
        self.play(*[FadeOut(m) for m in self.mobjects], run_time=run_time)

    def hook(self):
        mixed = [
            row
            for group in zip_longest(*(s.mosaic for s in self.stations if s.mosaic))
            for row in group
            if row is not None
        ]
        tiles = Group(*[photo(row, 3.9) for row in mixed[:16]])
        tiles.arrange_in_grid(rows=4, cols=4, buff=0.08)
        shade = Rectangle(width=10, height=17, stroke_width=0)
        shade.set_fill(BACKGROUND, 0.84)
        question = VGroup(
            tex("Wie viele", 80),
            tex("Pflanzenarten", 80),
            tex("findet man", 80),
            tex("einfach so nebenbei?", 66, PLANT),
        ).arrange(DOWN, buff=0.35)
        self.play(
            LaggedStart(*[FadeIn(t, scale=1.3) for t in tiles], lag_ratio=0.1),
            run_time=1.5,
        )
        self.play(FadeIn(shade), FadeIn(question, scale=1.15), run_time=0.7)
        self.wait(1.3)
        self.clear_all(0.4)

    def journey(self):
        world, geo, obs = self.map, self.geo, self.obs
        first = obs.species.notna() & ~obs.species.duplicated()
        world.show(station_view(self.stations[0]))

        panel = Rectangle(width=9.2, height=3.6, stroke_width=0)
        panel.set_fill(BACKGROUND, 0.85).move_to([0, 6.2, 0])
        labels = VGroup(
            tex("Funde", 40, MUTED).move_to([-1.2, 4.85, 0]),
            tex("Arten", 40, MUTED).move_to([2.9, 4.85, 0]),
        )
        found = Integer(0, font_size=64, color=PLANT_NEW)
        species = Integer(0, font_size=64, color=PLANT_NEW)
        date = VGroup()
        dates = {}
        note = tex("gestrichelt: Reihenfolge, kein Reiseweg", 24, MUTED)
        note.move_to([0, -5.45, 0])
        foot = VGroup(backing(note), note)

        def read(stamps, moment):
            rows = obs.stamp.isin(stamps)
            for number, value, x in (
                (found, rows.sum(), -2.7),
                (species, first[rows].sum(), 1.4),
            ):
                number.set_value(int(value)).set_color(PLANT_NEW)
                number.move_to([x, 4.88, 0])
            key = german_date(moment)
            if key not in dates:
                dates[key] = tex(key, 36).move_to([0, 5.6, 0])
            date.submobjects = [dates[key]]

        counted, waiting = set(), set(geo.index)
        read(counted, obs.time.min())
        hud = VGroup(panel, labels, found, species, date, foot)
        self.play(FadeIn(world, hud), run_time=0.5)
        self.add_foreground_mobjects(hud)

        def rain(end, seconds):
            batch = geo.loc[[i for i in waiting if geo.stamp[i] <= end]]
            order = batch.sort_values("time").index.to_numpy()
            stamps = sorted(s for s in obs.stamp if s <= end and s not in counted)
            delay = np.linspace(0, 0.75, len(order))
            before = set(counted)
            counted.update(stamps)
            waiting.difference_update(order)
            since = max(before, default=str(obs.time.min()))

            def fall(mobject, alpha):
                mobject.fallen[order] = np.clip((alpha - delay) / 0.25, 0, 1)
                mobject.draw_points()
                done = stamps[: int(round(alpha * len(stamps)))]
                read(before | set(done), pd.Timestamp(done[-1] if done else since))

            return UpdateFromAlphaFunc(world, fall, rate_func=linear, run_time=seconds)

        def move(goal, seconds, leg):
            start, legs = world.view, world.legs

            def fly(mobject, alpha):
                mobject.legs = legs + (leg - legs) * smooth(alpha)
                mobject.show(start.between(goal, smooth(alpha)) if alpha < 1 else goal)

            self.play(
                UpdateFromAlphaFunc(world, fly, rate_func=linear), run_time=seconds
            )

        stops = (LOCAL / "short.txt").read_text().splitlines()
        for index, station in enumerate(self.stations):
            if station.name not in stops:
                continue
            move(station_view(station), 1.2, index)
            title = tex(station.name, 72)
            detail = tex(
                f"{station.count} Funde, {month(station.rows.time.min())}", 36, MUTED
            )
            heading = VGroup(title, detail).arrange(DOWN, buff=0.15)
            if heading.width > 8.4:
                heading.scale_to_fit_width(8.4)
            heading.move_to([0, 6.75, 0])
            cards = [card(row, x) for row, x in zip(station.cards, (-1.6, 1.6))]
            self.add_foreground_mobjects(heading)
            self.play(
                rain(station.end, 1.9),
                LaggedStart(
                    *[FadeIn(c, shift=UP * 0.6, scale=0.85) for c in cards],
                    lag_ratio=0.4,
                    run_time=1.2,
                ),
            )
            self.wait(1.7)
            self.remove_foreground_mobjects(heading)
            self.play(*[FadeOut(c) for c in cards], FadeOut(heading), run_time=0.3)

        wide = View(self.wide.lon, self.wide.lat, self.wide.width * 0.95)
        wide.shift_y = -0.5
        move(wide, 1.5, len(self.stations) - 1)
        self.play(rain(obs.stamp.max(), 1.2))
        self.wait(1.5)
        self.remove_foreground_mobjects(hud)
        self.clear_all()

    def once(self):
        counts = self.obs.species.value_counts()
        total, single = len(counts), int((counts == 1).sum())
        columns = 18
        dots = VGroup(
            *[
                Dot(
                    [
                        (i % columns - (columns - 1) / 2) * 0.44,
                        2.4 - (i // columns) * 0.36,
                        0,
                    ],
                    0.135,
                    color=PLANT,
                )
                for i in range(total)
            ]
        )
        number = Integer(0, font_size=170, color=PLANT_NEW).move_to([0, 5.6, 0])
        words = VGroup(
            tex(f"von {total} Arten", 56), tex("nur ein einziges Mal gesehen", 48)
        ).arrange(DOWN, buff=0.2)
        words.move_to([0, 3.8, 0])
        lit = np.random.default_rng(1).permutation(total)[:single]
        clock = ValueTracker(0)

        def light(_, shown=[0]):
            target = int(round(clock.get_value() * single))
            for i in lit[shown[0] : target]:
                dots[i].set_color(PLANT_NEW)
            shown[0] = max(shown[0], target)
            number.set_value(shown[0]).set_color(PLANT_NEW).move_to([0, 5.6, 0])

        self.play(
            LaggedStart(*[FadeIn(d, scale=3) for d in dots], lag_ratio=0.004),
            run_time=1.2,
        )
        self.add(number)
        self.play(
            clock.animate.set_value(1),
            UpdateFromFunc(dots, light),
            FadeIn(words),
            run_time=2.2,
        )
        self.wait(1.8)
        self.clear_all()

    def outro(self):
        totals = VGroup(
            *[
                VGroup(tex(value, 92, PLANT_NEW), tex(label, 36)).arrange(
                    DOWN, buff=0.2
                )
                for value, label in (
                    (str(len(self.obs)), "Funde"),
                    (str(self.obs.species.nunique()), "Arten laut App"),
                    (str(self.obs.country.nunique()), "Länder"),
                )
            ]
        ).arrange(DOWN, buff=0.6)
        totals.move_to([0, 2.6, 0])
        logo = ImageMobject(str(DOWNLOADS / "flora-incognita-logo.png"))
        logo.scale_to_fit_width(4.4)
        paper = RoundedRectangle(
            width=logo.width + 0.7, height=logo.height + 0.5, corner_radius=0.2
        )
        paper.set_fill("#ffffff", 1).set_stroke(width=0)
        logo.move_to([0, -2.0, 0])
        paper.move_to(logo)
        words = VGroup(
            tex("Alle Daten aus meiner", 42),
            tex("Flora-Incognita-App", 46, PLANT),
        ).arrange(DOWN, buff=0.2)
        words.move_to([0, -4.3, 0])
        credit = tex("Karte: Natural Earth. Musik: Cleyton Kauffman (CC0)", 24, MUTED)
        credit.move_to([0, -5.6, 0])
        self.play(
            LaggedStart(*[FadeIn(t, shift=0.4 * UP) for t in totals], lag_ratio=0.3),
            run_time=1.4,
        )
        self.play(FadeIn(paper), FadeIn(logo), FadeIn(words, credit), run_time=0.8)
        self.wait(5)
