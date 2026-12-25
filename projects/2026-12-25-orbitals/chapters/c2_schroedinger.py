import numpy as np
from manim import *

from chapters.c1_classical import build_nucleus
from common import Graph, math, text
from style import *

TITLE = "Wellenfunktion und Schrödingergleichung"


def build_graph():
    return Graph(
        5, (-1.6, 1.2), 6.2, 4.2, (-6.4, -2.6), "r/a_0", r"\psi(r)/\psi(0)", [1, 2, 3]
    )


def play(scene):
    nucleus = scene.take("nucleus", build_nucleus)

    with scene.say(
        "Die Quantenmechanik beschreibt das Elektron durch eine Wellenfunktion Psi."
    ):
        rings = VGroup(
            *[
                Circle(radius=r, color=ELECTRON, stroke_width=14).set_stroke(
                    opacity=np.exp(-r / 1.4)
                )
                for r in np.arange(0.35, 4, 0.22)
            ]
        )
        name = math(r"\psi(\vec r)", size=72).move_to([4.8, 1.5, 0])
        scene.play(
            LaggedStart(*[GrowFromCenter(ring) for ring in rings], lag_ratio=0.1),
            Write(name),
            run_time=4,
        )
        scene.add(nucleus)

    equation = math(
        r"-\frac{\hbar^2}{2m}\nabla^2\psi",
        r"\;-\;",
        r"\frac{e^2}{4\pi\varepsilon_0 r}\,\psi",
        r"\;=\;",
        r"E\,\psi",
        size=60,
    )
    with scene.say(
        "Welche Wellen möglich sind, entscheidet die stationäre Schrödingergleichung."
    ):
        scene.play(
            FadeOut(rings, nucleus),
            ReplacementTransform(name, equation[0][-1]),
            FadeIn(equation),
        )
    scene.stage.pop("nucleus")

    braces = [
        VGroup(Brace(equation[i], DOWN, color=color))
        for i, color in ((0, ELECTRON), (2, NUCLEUS), (4, DENSITY))
    ]
    notes = [
        r"Krümmung: Bewegungsenergie",
        r"Anziehung des Kerns",
        r"Gesamtenergie",
    ]
    lines = [
        "Die Krümmung der Welle ist ihre Bewegungsenergie.",
        "Der zweite Term ist die Anziehung des Kerns.",
        "Rechts steht die Gesamtenergie.",
    ]
    for brace, note, line, index in zip(braces, notes, lines, (0, 2, 4)):
        color = brace[0].get_color()
        label = text(note, 38, color).next_to(brace, DOWN)
        with scene.say(line):
            scene.play(
                equation[index].animate.set_color(color),
                GrowFromCenter(brace[0]),
                FadeIn(label),
            )
        scene.play(FadeOut(brace, label), run_time=0.4)

    graph = build_graph()
    decay = ValueTracker(2.2)
    wave = always_redraw(
        lambda: graph.curve(lambda r: np.exp(-r / decay.get_value()), ELECTRON)
    )
    ansatz = math(r"\psi = e^{-r/a}", size=56, color=ELECTRON).move_to([3.6, 1.2, 0])
    with scene.say(
        "Für den Grundzustand probieren wir eine Welle, die exponentiell abfällt. Die Länge a ist noch unbekannt."
    ):
        scene.play(equation.animate.scale(0.75).to_edge(UP, buff=0.3))
        scene.play(FadeIn(graph), Write(ansatz))
        scene.play(Create(wave), run_time=2)

    laplace = math(
        r"\nabla^2 \psi = \left(\frac{1}{a^2} - \frac{2}{a r}\right)\psi", size=46
    ).next_to(ansatz, DOWN, buff=0.6)
    with scene.say(
        "Zweimal abgeleitet, entsteht die Funktion wieder, mit einem Vorfaktor."
    ):
        scene.play(TransformFromCopy(ansatz, laplace))

    inserted = math(
        r"E =",
        r"-\frac{\hbar^2}{2 m a^2}",
        r"+",
        r"\left(\frac{\hbar^2}{m a} - \frac{e^2}{4\pi\varepsilon_0}\right)",
        r"\frac{1}{r}",
        size=46,
    ).move_to([3.3, -2.2, 0])
    with scene.say("Es bleibt ein konstanter Teil und ein Teil, der vom Ort abhängt."):
        scene.play(TransformFromCopy(laplace, inserted), run_time=1.5)
        scene.play(Indicate(inserted[4], color=WRONG, scale_factor=1.6))

    # Local energy H psi / psi in hartree; flat only for the right length a.
    def local_energy(r):
        a = decay.get_value()
        value = -0.5 / a**2 + (1 / a - 1) / max(r, 0.02)
        return float(np.clip(value, -1.6, 1.2))

    def visible_from():
        a = decay.get_value()
        bound = 1.2 if a < 1 else -1.6
        return max((1 / a - 1) / (bound + 0.5 / a**2), 0.02)

    local = always_redraw(
        lambda: graph.curve(local_energy, DENSITY, x_min=visible_from())
    )
    local_name = text(r"linke Seite$/\psi$ in $E_{\mathrm h}$", 34, DENSITY)
    local_name.move_to(graph.axes.c2p(3.3, 0.55))
    with scene.say(
        "Die Energie muss aber überall gleich sein. Für das falsche a ist die gelbe Kurve krumm."
    ):
        scene.play(Create(local), FadeIn(local_name))
        scene.play(decay.animate.set_value(0.65), run_time=3)
        scene.play(decay.animate.set_value(1.8), run_time=2)

    with scene.say("Nur bei einem ganz bestimmten a wird sie waagerecht."):
        scene.play(decay.animate.set_value(1), run_time=3.5)

    solution = math(
        r"a = \frac{4\pi\varepsilon_0\hbar^2}{m e^2} = a_0",
        r"\qquad E = -13{,}6\,\mathrm{eV}",
        size=46,
        color=DENSITY,
    ).move_to(inserted)
    solution.set_x(2.9)
    with scene.say(
        "Diese Länge ist der Bohrsche Radius, die Energie minus dreizehn Komma sechs Elektronenvolt."
    ):
        scene.play(FadeOut(inserted))
        scene.play(FadeIn(solution))

    wave.clear_updaters()
    local.clear_updaters()
    final = math(r"\psi_{1s} = N\,e^{-r/a_0}", size=56, color=ELECTRON)
    final.move_to([3.6, 1.2, 0])
    scene.play(
        FadeOut(equation, laplace, solution, local, local_name),
        ReplacementTransform(ansatz, final),
    )
    scene.stage.update(graph=graph, wave=wave, formula=final)
