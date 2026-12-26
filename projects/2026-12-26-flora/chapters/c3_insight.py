import numpy as np
from manim import (
    DOWN,
    UP,
    Create,
    Dot,
    FadeIn,
    FadeOut,
    Integer,
    LaggedStart,
    Line,
    MoveAlongPath,
    UpdateFromFunc,
    ValueTracker,
    VGroup,
    VMobject,
    linear,
)

from style import BORDER_FINE, MUTED, PLANT, PLANT_NEW
from text import tex

LEFT_END, SPAN, BASE, TOP = -5.8, 11.6, -2.6, 2.2


def play(scene):
    obs = scene.obs
    first = obs.dropna(subset=["species"]).drop_duplicates("species").time
    start, end = obs.time.min(), obs.time.max()

    def x(moment):
        return LEFT_END + SPAN * ((moment - start) / (end - start))

    def y(count):
        return BASE + (TOP - BASE) * count / len(first)

    points = [[LEFT_END, BASE, 0]]
    for count, moment in enumerate(first, 1):
        points += [[x(moment), points[-1][1], 0], [x(moment), y(count), 0]]
    curve = VMobject(color=PLANT_NEW, stroke_width=6)
    curve.set_points_as_corners(points)

    headline = tex("Jede Reise ist ein Sprung", 52).move_to([0, 3.3, 0])
    axis = Line([LEFT_END, BASE, 0], [LEFT_END + SPAN, BASE, 0], color=BORDER_FINE)
    marks = VGroup()
    for station in scene.stations:
        if len(station.cards) <= 2:
            continue
        moment = station.rows.time.min()
        height = y((first < station.rows.time.max()).sum())
        name = tex(station.name, 30, MUTED)
        marks.add(name.move_to([x(moment), min(height + 0.65, TOP + 0.5), 0]))

    tip = Dot(points[0], color=PLANT_NEW, radius=0.13)
    running = Integer(0, font_size=72, color=PLANT_NEW).move_to([-4.6, 1.8, 0])
    unit = tex("Arten", 32, MUTED).next_to(running, DOWN, buff=0.2)

    def follow(number):
        share = (tip.get_y() - BASE) / (TOP - BASE)
        number.set_value(int(round(share * len(first)))).set_color(PLANT_NEW)
        number.move_to([-4.6, 1.8, 0])

    scene.play(FadeIn(headline, axis, unit), run_time=0.6)
    scene.add(running, tip)
    scene.play(
        Create(curve, rate_func=linear),
        MoveAlongPath(tip, curve, rate_func=linear),
        UpdateFromFunc(running, follow),
        run_time=5,
    )
    scene.play(
        LaggedStart(*[FadeIn(m, shift=0.3 * DOWN) for m in marks], lag_ratio=0.25),
        run_time=1.5,
    )
    scene.wait(1.5)
    scene.play(FadeOut(headline, axis, curve, marks, tip, running, unit), run_time=0.6)
    once(scene)


def once(scene):
    """One dot per species; those seen a single time light up."""
    counts = scene.obs.species.value_counts()
    total, single = len(counts), int((counts == 1).sum())
    columns = 30
    dots = VGroup(
        *[
            Dot([(i % columns - (columns - 1) / 2) * 0.42, 0, 0], 0.125, color=PLANT)
            for i in range(total)
        ]
    )
    for i, dot in enumerate(dots):
        dot.set_y(1.2 - (i // columns) * 0.34)
    number = Integer(0, font_size=120, color=PLANT_NEW).move_to([0, 3.0, 0])
    line = tex(f"von {total} Arten nur ein einziges Mal gesehen", 48)
    line.move_to([0, 2.0, 0])
    more = tex(f"Keine Art öfter als {int(counts.max())}-mal", 42, PLANT)
    more.move_to([0, -3.5, 0])
    lit = np.random.default_rng(1).permutation(total)[:single]

    scene.play(
        LaggedStart(*[FadeIn(d, scale=3) for d in dots], lag_ratio=0.004),
        run_time=1.8,
    )

    def light(_, shown=[0]):
        target = int(round(clock.get_value() * single))
        for i in lit[shown[0] : target]:
            dots[i].set_color(PLANT_NEW).scale(1.25)
        shown[0] = max(shown[0], target)
        number.set_value(shown[0]).set_color(PLANT_NEW).move_to([0, 3.0, 0])

    clock = ValueTracker(0)
    scene.add(number)
    scene.play(
        clock.animate.set_value(1),
        UpdateFromFunc(dots, light),
        FadeIn(line),
        run_time=3,
    )
    scene.play(FadeIn(more, shift=0.2 * UP), run_time=0.6)
    scene.wait(2)
    scene.play(FadeOut(dots, number, line, more), run_time=0.6)
