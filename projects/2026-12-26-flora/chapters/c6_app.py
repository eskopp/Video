from manim import DOWN, UP, FadeIn, FadeOut, ImageMobject, RoundedRectangle, VGroup

from paths import DOWNLOADS
from style import PLANT, TEXT
from text import tex

SENTENCES = [
    ("Alle Daten stammen aus meiner Flora-Incognita-App.",),
    (
        "Die TU Ilmenau und das Max-Planck-Institut für Biogeochemie Jena",
        "entwickeln sie. Sie erkennt mehr als 30\\,000 Pflanzenarten.",
    ),
    ("Sie ist kostenlos, werbefrei und hilft mit den Funden der Forschung.",),
]


def play(scene):
    logo = ImageMobject(str(DOWNLOADS / "flora-incognita-logo.png"))
    logo.scale_to_fit_height(2.1)
    paper = RoundedRectangle(
        width=logo.width + 0.8, height=logo.height + 0.6, corner_radius=0.2
    )
    paper.set_fill("#ffffff", 1).set_stroke(width=0)
    logo.move_to([0, 2.2, 0])
    paper.move_to(logo)

    blocks = VGroup(
        *[
            VGroup(
                *[tex(line, 34, PLANT if i == 0 else TEXT) for line in lines]
            ).arrange(DOWN, buff=0.15)
            for i, lines in enumerate(SENTENCES)
        ]
    ).arrange(DOWN, buff=0.6)
    blocks.move_to([0, -1.1, 0])

    scene.play(FadeIn(paper), FadeIn(logo), run_time=1)
    for block in blocks:
        scene.play(FadeIn(block, shift=0.2 * UP), run_time=0.8)
        scene.wait(1.6)
    scene.wait(2)
    scene.play(FadeOut(paper), FadeOut(logo), FadeOut(blocks), run_time=1.5)
