import numpy as np
from manim import *

from chapters.c3_born import build_density_graph
from common import Cloud, math, text
from isosurface import surface
from physics import sample_slice
from style import *

TITLE = "Das 1s-Orbital entsteht"
CENTER = np.array([-3.5, 0.2, 0])
RADIUS = 3.0
EXTENT = 3.2


def play(scene):
    graph = scene.take("graph", build_density_graph)
    curve = scene.take("wave", lambda: graph.curve(lambda r: np.exp(-2 * r)))
    formula = scene.take(
        "formula",
        lambda: math(
            r"\psi_{1s} = \frac{1}{\sqrt{\pi a_0^3}}\, e^{-r/a_0}", size=52
        ).move_to([3.6, 0.3, 0]),
    )

    small = build_density_graph()
    small.scale(0.85).move_to([3.6, -0.5, 0])
    positions = sample_slice(2400)
    cloud = Cloud(positions, np.ones(len(positions)), EXTENT, RADIUS, center=CENTER)
    cloud.shown = 0
    cloud.redraw()
    nucleus = Dot(CENTER, radius=0.12, color=NUCLEUS)
    note = text(r"Schnitt durch den Kern", 32, CLASSICAL).to_corner(UL)

    with scene.say(
        "Was würden wir messen? Wir bestimmen den Ort, jedes Mal an einem neuen, gleich präparierten Atom."
    ):
        scene.play(
            formula.animate.scale(0.75).to_corner(UR),
            graph.animate.become(small),
            curve.animate.become(small.curve(lambda r: np.exp(-2 * r))),
            FadeIn(nucleus, note),
        )
        scene.add(cloud, nucleus)
        scene.play(cloud.change(shown=25), run_time=4, rate_func=linear)

    with scene.say(
        "Kein Punkt zeigt eine Bahn. Erst viele Punkte zusammen ergeben ein Muster."
    ):
        scene.play(cloud.change(shown=500), run_time=5, rate_func=rush_into)

    with scene.say("Die Punktdichte folgt genau dem Betragsquadrat."):
        scene.play(cloud.change(shown=2400), run_time=3)
        r = ValueTracker(0.05)
        ring = always_redraw(
            lambda: Circle(
                radius=r.get_value() * RADIUS / EXTENT,
                color=DENSITY,
                stroke_width=LINE,
            ).move_to(CENTER)
        )
        tracer = always_redraw(
            lambda: Dot(
                graph.axes.c2p(r.get_value(), np.exp(-2 * r.get_value())),
                radius=0.1,
                color=DENSITY,
            )
        )
        scene.play(cloud.change(brightness=0.6), FadeIn(ring, tracer))
        scene.play(r.animate.set_value(2.8), run_time=4)

    xyz, signs, extent = Cloud.data("1s", 2600)
    with scene.say(
        "Im Raum entsteht eine Wolke ohne scharfen Rand, die in alle Richtungen gleich aussieht."
    ):
        ring.clear_updaters()
        tracer.clear_updaters()
        scene.play(FadeOut(ring, tracer, graph, curve, note, formula))
        scene.play(
            cloud.change(
                center_point=ORIGIN,
                xyz=xyz[:2400],
                rgb=Cloud.colors(signs[:2400]),
                extent=extent,
                radius=3.2,
                brightness=0.9,
                tilt=0.35,
            ),
            nucleus.animate.move_to(ORIGIN),
            run_time=2.5,
        )
        cloud.start_spinning()

    per_a0 = cloud.radius / cloud.extent
    percent = ValueTracker(0.1)

    def resize(body):
        level = round(percent.get_value() * 50) / 50
        body.set_mesh(surface("1s", level, 64))
        body.radius = per_a0 * body.extent

    body = scene.body("1s", probability=0.1, radius=1, axes=False, points=64)
    resize(body)
    scene.remove(cloud, nucleus)
    scene.add(body, cloud)
    readout = always_redraw(
        lambda: math(
            rf"P = {round(percent.get_value() * 100)}\,\%", size=60, color=DENSITY
        ).to_corner(UR)
    )
    with scene.say(
        "Nun verbinden wir die Punkte gleicher Dichte zu einer Fläche. Sie wächst, bis sie neunzig Prozent der Wahrscheinlichkeit umschließt."
    ):
        body.add_updater(resize)
        scene.play(body.change(opacity=1), FadeIn(readout))
        scene.play(percent.animate.set_value(0.9), run_time=5)
        body.clear_updaters()
        readout.clear_updaters()

    with scene.say(
        "Diese Fläche ist keine Wand und keine Grenze des Elektrons. Sie markiert nur den Bereich, in dem wir es mit neunzig Prozent Wahrscheinlichkeit finden. Auch außerhalb kann es gemessen werden."
    ):
        scene.play(cloud.change(shown=150), run_time=3)
        scene.wait(3)
        cloud.clear_updaters()
        scene.play(cloud.change(shown=0), run_time=2)

    scene.remove(cloud)
    body.axes = True
    body.start_turning(0.35)
    names = body.axis_names()
    label = math("1s", size=80).to_corner(UL)
    with scene.say(
        "Übrig bleibt der Körper, den man aus dem Chemieunterricht kennt: das eins s Orbital."
    ):
        scene.play(
            body.change(radius=3.0, tilt=0.45), FadeIn(names, label), FadeOut(readout)
        )
        scene.wait(2)

    scene.stage.clear()
    scene.stage.update(body=body, names=names, name=label)
