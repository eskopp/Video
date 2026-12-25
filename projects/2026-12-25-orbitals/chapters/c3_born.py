import numpy as np
from manim import *

from chapters.c2_schroedinger import build_graph
from common import Graph, math, text
from style import *

TITLE = "Die Bornsche Wahrscheinlichkeitsinterpretation"


def build_density_graph(corner=(-6.4, -2.6)):
    return Graph(
        5,
        (0, 1.2),
        6.2,
        4.2,
        corner,
        "r/a_0",
        r"|\psi(r)|^2/|\psi(0)|^2",
        [1, 2, 3],
    )


def play(scene):
    graph = scene.take("graph", build_graph)
    wave = scene.take("wave", lambda: graph.curve(lambda r: np.exp(-r), ELECTRON))
    formula = scene.take(
        "formula",
        lambda: math(r"\psi_{1s} = N\,e^{-r/a_0}", size=56, color=ELECTRON).move_to(
            [3.6, 1.2, 0]
        ),
    )

    with scene.say(
        "Aber was bedeutet Psi? Eine verschmierte Ladung ist es nicht. Max Born "
        "schlug neunzehnhundertsechsundzwanzig eine andere Deutung vor."
    ):
        question = math(r"\psi = \,?", size=90).move_to([3.6, -1, 0])
        scene.play(Write(question))

    density = build_density_graph()
    squared = density.curve(lambda r: np.exp(-2 * r))
    born = math(r"|\psi|^2", r"= N^2\, e^{-2r/a_0}", size=56).move_to([3.6, -0.3, 0])
    born[0].set_color(DENSITY)
    with scene.say(
        "Man quadriert den Betrag. Aus der Wellenfunktion wird eine "
        "Wahrscheinlichkeitsdichte. Sie ist nie negativ und fällt doppelt so schnell."
    ):
        scene.play(FadeOut(question))
        scene.play(TransformFromCopy(formula, born))
        scene.play(
            ReplacementTransform(graph, density),
            ReplacementTransform(wave, squared),
            run_time=2.5,
        )

    with scene.say(
        "Dichte heißt: Wahrscheinlichkeit pro Volumen. Erst wenn man mit einem "
        "kleinen Volumen d V multipliziert, erhält man eine Wahrscheinlichkeit."
    ):
        r = ValueTracker(0.6)
        column = always_redraw(
            lambda: density.axes.get_area(
                squared,
                x_range=[r.get_value(), r.get_value() + 0.25],
                color=DENSITY,
                opacity=0.7,
            )
        )
        probability = math(r"dP = |\psi|^2\, dV", size=60).move_to([3.6, -2.2, 0])
        scene.play(FadeIn(column), Write(probability))
        scene.play(r.animate.set_value(2), run_time=2.5)
        scene.play(r.animate.set_value(0.2), run_time=2)

    with scene.say(
        "Irgendwo muss das Elektron sein. Summiert man über den ganzen Raum, muss "
        "genau eins herauskommen. Diese Bedingung legt den Faktor N fest."
    ):
        column.clear_updaters()
        integral = math(
            r"\int |\psi|^2\, dV",
            r"= \int_0^\infty N^2 e^{-2r/a_0}\, 4\pi r^2\, dr",
            size=42,
        )
        integral.arrange(DOWN, aligned_edge=LEFT).move_to([3.7, 0.2, 0])
        one = math(r"= N^2 \pi a_0^3 = 1", size=50).next_to(integral, DOWN, buff=0.4)
        area = density.axes.get_area(
            squared, x_range=[0, 5], color=DENSITY, opacity=0.4
        )
        scene.play(FadeOut(column, formula, born, probability))
        scene.play(FadeIn(area), Write(integral), run_time=2.5)
        scene.play(Write(one))

    with scene.say(
        "Damit ist die Wellenfunktion des Grundzustands vollständig bestimmt."
    ):
        final = math(
            r"\psi_{1s} = \frac{1}{\sqrt{\pi a_0^3}}\, e^{-r/a_0}", size=52
        ).move_to([3.6, 0.3, 0])
        scene.play(FadeOut(area), TransformMatchingShapes(VGroup(integral, one), final))

    scene.stage.update(graph=density, wave=squared, formula=final)
