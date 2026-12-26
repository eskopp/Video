from itertools import zip_longest

from manim import DOWN, FadeIn, FadeOut, Group, LaggedStart, Rectangle, Write

from common import photo
from style import BACKGROUND, PLANT
from text import tex


def wall(scene, start=0):
    """Two rows of photos, mixed across all stations."""
    mixed = [
        row
        for group in zip_longest(
            *(s.mosaic[start : start + 3] for s in scene.stations if s.mosaic)
        )
        for row in group
        if row is not None
    ]
    tiles = Group(*[photo(row, 3.9) for row in mixed[:18]])
    tiles.arrange_in_grid(rows=2, cols=9, buff=0.06).scale_to_fit_width(14.1)
    return tiles


def play(scene):
    tiles = wall(scene)
    scene.play(
        LaggedStart(*[FadeIn(t, scale=1.3) for t in tiles], lag_ratio=0.12),
        run_time=3,
    )
    shade = Rectangle(width=15, height=9, stroke_width=0).set_fill(BACKGROUND, 0.82)
    question = tex("Wie viele Pflanzenarten findet man", 64)
    answer = tex("einfach so nebenbei?", 64, PLANT).next_to(question, DOWN, buff=0.35)
    Group(question, answer).move_to([0, 0, 0])
    scene.play(FadeIn(shade), Write(question), run_time=1.2)
    scene.play(Write(answer), run_time=0.9)
    scene.wait(1.4)
    scene.play(*[FadeOut(m) for m in scene.mobjects], run_time=0.6)
