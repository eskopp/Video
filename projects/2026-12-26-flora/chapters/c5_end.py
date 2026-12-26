from manim import DOWN, FadeIn, FadeOut, LaggedStart, Rectangle, VGroup

from chapters.c1_hook import wall
from common import month
from style import BACKGROUND, MUTED, PLANT, PLANT_NEW
from text import tex


def play(scene):
    tiles = wall(scene, start=3)
    scene.play(LaggedStart(*[FadeIn(t) for t in tiles], lag_ratio=0.08), run_time=2.2)
    scene.wait(0.6)
    shade = Rectangle(width=15, height=9, stroke_width=0).set_fill(BACKGROUND, 0.87)
    obs = scene.obs
    totals = (
        (len(obs), "Funde"),
        (obs.species.nunique(), "Arten laut App"),
        (obs.country.nunique(), "Länder"),
    )
    numbers = VGroup()
    for x, (value, words) in zip((-4.4, 0, 4.4), totals):
        numbers.add(
            tex(str(value), 96, PLANT_NEW).move_to([x, 1.0, 0]),
            tex(words, 34).move_to([x, 0.0, 0]),
        )
    period = tex(f"{month(obs.time.min())} bis {month(obs.time.max())}", 32, PLANT)
    period.move_to([0, -1.2, 0])
    credits = VGroup(
        tex("Daten: Flora Incognita. Karte: Natural Earth.", 24, MUTED),
        tex("Rote Liste: BfN 2018. Schutz: Bundesartenschutzverordnung.", 24, MUTED),
        tex("Musik: Underwater Theme, Cleyton Kauffman (CC0)", 24, MUTED),
    ).arrange(DOWN, buff=0.15)
    credits.move_to([0, -3.1, 0])
    scene.play(FadeIn(shade, numbers), run_time=1.2)
    scene.play(FadeIn(period, credits), run_time=0.8)
    scene.wait(4)
    scene.play(*[FadeOut(m) for m in scene.mobjects], run_time=1.5)
