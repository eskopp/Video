import numpy as np
import pandas as pd
from manim import (
    DOWN,
    LEFT,
    UL,
    UP,
    FadeIn,
    FadeOut,
    Group,
    LaggedStart,
    Rectangle,
    UpdateFromAlphaFunc,
    VGroup,
    linear,
    smooth,
)

from common import month, photo
from geo import place_names
from style import BACKGROUND, LATIN, MUTED, TEXT
from text import tex
from timeline import Timeline

SHIFT_X, SHIFT_Y = -3.7, 0.6
CARD_HEIGHT, CARD_Y = 5.9, 0.8


def backing(mobject):
    box = Rectangle(
        width=mobject.width + 0.4, height=mobject.height + 0.35, stroke_width=0
    )
    return box.set_fill(BACKGROUND, 0.9).move_to(mobject)


def lines(text, size, color, width, italic=False):
    """One line if it fits, else two, split at the space or hyphen nearest the middle."""

    def line(part):
        return tex(rf"\textit{{{part}}}" if italic else part, size, color)

    whole = line(text)
    cuts = [i + 1 for i, letter in enumerate(text) if letter in " -"]
    if whole.width > width and cuts:
        cut = min(cuts, key=lambda i: abs(i - len(text) / 2))
        whole = VGroup(line(text[:cut].strip()), line(text[cut:]))
        whole.arrange(DOWN, buff=0.08)
    if whole.width > width:
        whole.scale_to_fit_width(width)
    return whole


def card(row, x):
    picture = photo(row, CARD_HEIGHT).move_to([x, CARD_Y, 0])
    width = picture.width - 0.2
    name = lines(row.name.replace(" (Artengruppe)", ""), 32, TEXT, width)
    latin = lines(row.scientific, 30, LATIN, width, italic=True)
    words = VGroup(name, latin).arrange(DOWN, buff=0.14)
    words.move_to(picture).align_to(picture, DOWN).shift(0.2 * UP)
    return Group(picture, backing(words), words)


def play(scene):
    world, geo, obs = scene.map, scene.geo, scene.obs
    world.show(scene.wide)
    first_of_species = obs.species.notna() & ~obs.species.duplicated()
    timeline = Timeline(obs.time)
    scene.play(FadeIn(world), run_time=0.8)
    scene.play(FadeIn(timeline, shift=UP * 0.4), run_time=0.6)
    scene.add_foreground_mobjects(timeline)

    counted = set()
    waiting = set(geo.index)
    clock = [obs.time.min()]

    def rain(end, seconds):
        """Drop everything up to the end date while date and totals run along."""
        batch = geo.loc[[i for i in waiting if geo.stamp[i] <= end]]
        order = batch.sort_values("time").index.to_numpy()
        stamps = sorted(s for s in obs.stamp if s <= end and s not in counted)
        delay = np.linspace(0, 0.75, len(order))
        before = set(counted)
        since = clock[0]
        counted.update(stamps)
        waiting.difference_update(order)

        def fall(mobject, alpha):
            mobject.fallen[order] = np.clip((alpha - delay) / 0.25, 0, 1)
            mobject.draw_points()
            done = stamps[: int(round(alpha * len(stamps)))]
            found = obs.stamp.isin(before | set(done))
            now = pd.Timestamp(done[-1]) if done else since
            clock[0] = max(clock[0], now)
            timeline.update_to(clock[0], found.sum(), first_of_species[found].sum())

        return UpdateFromAlphaFunc(world, fall, rate_func=linear, run_time=seconds)

    def move(goal, seconds, leg=None):
        start, legs = world.view, world.legs
        target = legs if leg is None else leg

        def fly(mobject, alpha):
            mobject.legs = legs + (target - legs) * smooth(alpha)
            mobject.show(start.between(goal, smooth(alpha)) if alpha < 1 else goal)

        scene.play(UpdateFromAlphaFunc(world, fly, rate_func=linear), run_time=seconds)

    for index, station in enumerate(scene.stations):
        major = len(station.cards) > 2
        move(station.view(SHIFT_X, SHIFT_Y), 2.2 if major else 1.7, leg=index)

        title = tex(station.name, 60)
        detail = tex(
            f"{station.count} Funde, {month(station.rows.time.min())}", 32, MUTED
        )
        heading = VGroup(title, detail).arrange(DOWN, buff=0.15, aligned_edge=LEFT)
        heading.to_corner(UL, buff=0.45)
        heading = VGroup(backing(heading), heading)
        labels = place_names(world.view, right=-0.8, limit=4, avoid=heading[0])
        places = (1.85, 4.95) if len(station.cards) > 1 else (3.6,)
        cards = [card(row, x) for row, x in zip(station.cards, places)]
        scene.add(labels, heading[0])

        arriving = [FadeIn(c, shift=UP * 0.5, scale=0.85) for c in cards]
        scene.play(
            rain(station.end, 3.2 if major else 2.2),
            FadeIn(heading, shift=DOWN * 0.2),
            *([LaggedStart(*arriving, lag_ratio=0.5, run_time=2)] if cards else []),
        )
        scene.wait(1.6 if major else 1.4)
        if major:
            latest = card(station.cards[2], places[0])
            scene.play(
                FadeOut(cards[0], shift=LEFT * 0.5),
                FadeIn(latest, shift=UP * 0.6),
                run_time=0.9,
            )
            cards[0] = latest
            scene.wait(2.2)
        scene.play(*[FadeOut(c) for c in cards], FadeOut(heading, labels), run_time=0.5)

    move(scene.wide, 2.5)
    scene.play(rain(obs.stamp.max(), 1.5))
    scene.wait(2)
    scene.remove_foreground_mobjects(timeline)
    scene.play(FadeOut(world, timeline), run_time=0.8)
