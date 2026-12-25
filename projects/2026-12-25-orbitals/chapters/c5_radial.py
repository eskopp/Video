import numpy as np
from manim import *

from body import CrossSection, OrbitalBody
from common import Graph, math, text
from physics import radial_density
from style import *

TITLE = "Die radiale Wahrscheinlichkeitsverteilung"
CENTER = np.array([-3.7, 0.2, 0])


def build_body():
    return OrbitalBody("1s", radius=3.0, tilt=0.45)


def play(scene):
    body = scene.take("body", build_body)
    names = scene.take("names", body.axis_names)
    label = scene.take("name", lambda: math("1s", size=80).to_corner(UL))
    cut = CrossSection("1s", radius=3.0, center=CENTER)
    nucleus = Dot(CENTER, radius=0.12, color=NUCLEUS)
    scale = cut.radius / cut.extent

    graph = Graph(
        5, (0, 1.2), 5.5, 3.6, (0.4, -1.6), "r/a_0", r"r^2,\;|\psi|^2,\;P(r)", [1, 2, 3]
    )
    r = ValueTracker(0.3)

    def shell():
        radius = r.get_value() * scale
        return Annulus(
            inner_radius=max(radius - 0.12, 0),
            outer_radius=radius + 0.12,
            color=DENSITY,
            fill_opacity=0.55,
            stroke_width=0,
        ).move_to(CENTER)

    with scene.say(
        "Eine andere Frage: In welchem Abstand vom Kern finden wir das Elektron "
        "am häufigsten? Die Dichte ist am Kern am größten. Also ganz innen?"
    ):
        body.clear_updaters()
        names.clear_updaters()
        scene.play(
            FadeOut(names, label),
            body.change(center_point=CENTER, opacity=0, yaw=0, tilt=0),
            FadeIn(cut),
            FadeIn(graph),
        )
        scene.remove(body)
        scene.add(nucleus)
        ring = always_redraw(shell)
        scene.play(FadeIn(ring))
        scene.play(r.animate.set_value(2.4), run_time=2.5)
        scene.play(r.animate.set_value(0.3), run_time=1.5)

    volume = math(r"dV = 4\pi r^2\, dr", size=48).move_to([3.5, 3.1, 0])
    square = graph.curve(lambda x: x**2 / 4, CLASSICAL, x_max=2.19)
    falling = graph.curve(lambda x: np.exp(-2 * x), ELECTRON)
    with scene.say(
        "Nein. Zum selben Abstand gehört eine ganze Kugelschale, und ihr Volumen "
        "wächst mit r Quadrat. Ganz innen gibt es kaum Platz."
    ):
        scene.play(Write(volume))
        scene.play(Create(square), r.animate.set_value(2.6), run_time=4)

    with scene.say("Gleichzeitig fällt die Dichte exponentiell ab."):
        scene.play(Create(falling), r.animate.set_value(0.3), run_time=2.5)

    product = math(
        r"P(r)\,dr",
        r"= |\psi|^2\, 4\pi r^2\, dr",
        r"= \frac{4 r^2}{a_0^3}\, e^{-2r/a_0}\, dr",
        size=42,
    ).arrange(RIGHT, buff=0.15)
    product[0].set_color(DENSITY)
    product.to_edge(DOWN, buff=0.35)

    def distribution(x):
        return radial_density("1s", x) / radial_density("1s", 1)

    with scene.say(
        "Die Wahrscheinlichkeit für die Schale ist das Produkt aus beidem. Aus "
        "etwas Wachsendem und etwas Fallendem entsteht ein Maximum."
    ):
        scene.play(TransformFromCopy(volume, product), run_time=1.5)
        total = graph.curve(distribution)
        scene.play(
            TransformFromCopy(square, total),
            square.animate.set_stroke(opacity=0.35),
            falling.animate.set_stroke(opacity=0.35),
            run_time=2.5,
        )

    peak = graph.axes.c2p(1, 1)
    with scene.say(
        "Leitet man ab und setzt null, liegt das Maximum bei r gleich a null. Der "
        "Bohrsche Radius taucht wieder auf, jetzt als wahrscheinlichster Abstand."
    ):
        derivative = math(
            r"\frac{dP}{dr} \propto r\left(1 - \frac{r}{a_0}\right) e^{-2r/a_0} = 0",
            size=40,
        ).move_to(product)
        scene.play(TransformMatchingShapes(product, derivative))
        scene.play(r.animate.set_value(1), run_time=2)
        drop = DashedLine(graph.axes.c2p(1, 0), peak, color=DENSITY)
        result = math(r"r_{\max} = a_0", size=48, color=DENSITY).next_to(
            peak, RIGHT, buff=0.35
        )
        scene.play(Create(drop), Write(result))

    with scene.say(
        "Der Mittelwert liegt weiter außen, bei anderthalb a null, weil die "
        "Verteilung einen langen Ausläufer hat."
    ):
        mean = DashedLine(
            graph.axes.c2p(1.5, 0),
            graph.axes.c2p(1.5, distribution(1.5)),
            color=TEXT,
        )
        value = math(r"\langle r\rangle = 1{,}5\,a_0", size=42).next_to(
            graph.axes.c2p(2.1, 0.55), RIGHT, buff=0.1
        )
        scene.play(Create(mean), Write(value), r.animate.set_value(1.5))

    ring.clear_updaters()
    scene.play(
        FadeOut(ring, graph, square, falling, total, drop, result, mean, value),
        FadeOut(volume, derivative, nucleus),
    )
    body = scene.body("1s", radius=3.0, tilt=0.45)
    label = math("1s", size=80).to_corner(UL)
    names = body.axis_names()
    scene.play(
        FadeOut(cut),
        body.change(opacity=1),
        FadeIn(names, label),
    )
    scene.remove(cut)
    body.start_turning(0.35)
    scene.stage.update(body=body, names=names, name=label)
