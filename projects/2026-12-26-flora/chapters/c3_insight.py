from manim import DOWN, UP, Create, FadeIn, FadeOut, Line, VGroup, VMobject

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
    for station in scene.stations[1:]:
        moment = station.rows.time.min()
        height = y((first < station.rows.time.max()).sum())
        name = tex(station.name, 28, MUTED)
        name.move_to([x(moment), min(height + 0.55, TOP + 0.4), 0])
        marks.add(name.shift(0.1 * UP))
    total = tex(f"{len(first)} Arten", 40, PLANT_NEW)
    total.move_to([LEFT_END + SPAN - 0.6, BASE - 0.5, 0])

    scene.play(FadeIn(headline, axis), run_time=0.6)
    scene.play(Create(curve), run_time=3.5)
    scene.play(FadeIn(marks, total), run_time=0.8)
    scene.wait(2)
    scene.play(FadeOut(headline, axis, curve, marks, total), run_time=0.6)

    most = int(obs.species.value_counts().max())
    once = int((obs.species.value_counts() == 1).sum())
    big = tex(str(once), 200, PLANT_NEW).move_to([0, 0.8, 0])
    line = tex(f"von {len(first)} Arten nur ein einziges Mal gesehen", 48).next_to(
        big, DOWN, buff=0.5
    )
    more = tex(f"Keine Art öfter als {most}-mal", 36, PLANT).next_to(
        line, DOWN, buff=0.6
    )
    scene.play(FadeIn(big, scale=1.4), run_time=0.7)
    scene.play(FadeIn(line, shift=0.2 * UP), run_time=0.7)
    scene.wait(1)
    scene.play(FadeIn(more), run_time=0.6)
    scene.wait(1.8)
    scene.play(FadeOut(big, line, more), run_time=0.6)
