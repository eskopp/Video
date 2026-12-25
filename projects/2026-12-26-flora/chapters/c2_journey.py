import numpy as np
from manim import (
    DOWN,
    LEFT,
    RIGHT,
    UP,
    FadeIn,
    FadeOut,
    Group,
    Integer,
    LaggedStart,
    Rectangle,
    UpdateFromAlphaFunc,
    VGroup,
    linear,
    smooth,
)

from common import month, photo
from geo import place_names
from style import BACKGROUND, MUTED, PLANT, PLANT_NEW
from text import tex

SHIFT = -3.9


def backing(mobject):
    box = Rectangle(
        width=mobject.width + 0.4, height=mobject.height + 0.35, stroke_width=0
    )
    return box.set_fill(BACKGROUND, 0.82).move_to(mobject)


def card(row, x):
    picture = photo(row, 4.9).move_to([x, 0.15, 0])
    name = tex(row.name.replace(" (Artengruppe)", ""), 26)
    latin = tex(rf"\textit{{{row.scientific}}}", 20, PLANT)
    words = VGroup(name, latin).arrange(DOWN, buff=0.12)
    if words.width > 2.3:
        words.scale_to_fit_width(2.3)
    words.next_to(picture, DOWN, buff=0.15)
    return Group(backing(words), picture, words)


def play(scene):
    world, geo = scene.map, scene.geo
    world.show(scene.wide)
    scene.play(FadeIn(world), run_time=0.8)

    first_of_species = scene.obs.species.notna() & ~scene.obs.species.duplicated()
    counters = [
        (Integer(0, font_size=56, color=PLANT_NEW), tex("Funde", 28, MUTED), 3.7),
        (Integer(0, font_size=56, color=PLANT_NEW), tex("Arten", 28, MUTED), 5.7),
    ]

    def count(stamps):
        found = scene.obs.stamp.isin(stamps)
        values = (found.sum(), first_of_species[found].sum())
        for (number, unit, x), value in zip(counters, values):
            number.set_value(int(value)).set_color(PLANT_NEW).move_to([x, 3.55, 0])
            unit.move_to([x, 3.05, 0])

    count([])
    corner = Rectangle(width=4.2, height=1.2, stroke_width=0)
    corner.set_fill(BACKGROUND, 0.88).move_to([4.7, 3.35, 0])
    hud = [corner, *[m for number, unit, _ in counters for m in (number, unit)]]
    scene.add_foreground_mobjects(*hud)

    counted = set()
    waiting = set(geo.index)

    def rain(batch, stamps, seconds):
        """Drop the dots in time order while the counters run up."""
        order = geo.loc[batch].sort_values("time").index.to_numpy()
        stamps = sorted(stamps)
        delay = np.linspace(0, 0.75, len(order))
        before = set(counted)

        def fall(mobject, alpha):
            mobject.fallen[order] = np.clip((alpha - delay) / 0.25, 0, 1)
            mobject.draw_points()
            count(before | set(stamps[: int(round(alpha * len(stamps)))]))

        counted.update(stamps)
        waiting.difference_update(batch)
        return UpdateFromAlphaFunc(world, fall, rate_func=linear, run_time=seconds)

    def move(goal, seconds, leg=None):
        start, legs = world.view, world.legs
        target = legs if leg is None else leg

        def fly(mobject, alpha):
            mobject.legs = legs + (target - legs) * smooth(alpha)
            mobject.show(start.between(goal, smooth(alpha)) if alpha < 1 else goal)

        scene.play(UpdateFromAlphaFunc(world, fly, rate_func=linear), run_time=seconds)

    for index, station in enumerate(scene.stations):
        move(station.view(SHIFT), 1.6, leg=index)

        first = station.rows.time.min()
        title = tex(station.name, 60)
        detail = tex(f"{station.count} Funde, {month(first)}", 30, MUTED)
        heading = VGroup(title, detail).arrange(DOWN, buff=0.15, aligned_edge=LEFT)
        heading.to_corner(DOWN + LEFT, buff=0.45)
        heading = VGroup(backing(heading), heading)
        labels = place_names(world.view, right=-1.0, limit=4)
        cards = [card(row, x) for row, x in zip(station.cards, (0.35, 2.85, 5.35))]
        scene.add(labels, heading[0])
        batch = geo.index[geo.stamp.isin(station.rows.stamp)].intersection(
            list(waiting)
        )
        scene.play(
            rain(list(batch), set(station.rows.stamp) - counted, 2.4),
            FadeIn(heading, shift=UP * 0.2),
            LaggedStart(
                *[FadeIn(c, shift=UP * 0.5, scale=0.85) for c in cards],
                lag_ratio=0.45,
                run_time=2.2,
            ),
        )
        scene.wait(2.2)
        scene.play(*[FadeOut(c) for c in cards], FadeOut(heading, labels), run_time=0.5)

    move(scene.wide, 2)
    scene.play(rain(list(waiting), set(scene.obs.stamp) - counted, 2))
    scene.wait(1.6)
    scene.remove_foreground_mobjects(*hud)
    scene.play(FadeOut(world, *hud), run_time=0.8)
