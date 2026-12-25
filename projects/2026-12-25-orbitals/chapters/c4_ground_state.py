import numpy as np
from manim import *

from chapters.c3_born import build_density_graph
from common import Cloud, math, text
from physics import sample_slice
from style import *

TITLE = "Das 1s-Orbital entsteht"
CENTER = np.array([-3.5, 0.2, 0])
RADIUS = 3.0
EXTENT = 3.2
R90 = 2.661


def sphere_rings(cloud):
    angle = np.linspace(0, TAU, 80)
    circle = R90 * np.column_stack([np.cos(angle), np.sin(angle), 0 * angle])
    rings = [circle]
    for k in range(3):
        phi = k * PI / 3
        rings.append(
            R90
            * np.column_stack(
                [
                    np.cos(angle) * np.cos(phi),
                    np.cos(angle) * np.sin(phi),
                    np.sin(angle),
                ]
            )
        )
    group = VGroup()
    for points in rings:
        ring = VMobject(color=DENSITY, stroke_width=THIN)
        ring.set_points_as_corners(cloud.project(points))
        group.add(ring)
    return group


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
        "Im Raum entsteht eine Wolke ohne scharfen Rand: das eins s Orbital."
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
                brightness=0.85,
                tilt=0.35,
            ),
            nucleus.animate.move_to(ORIGIN),
            run_time=2.5,
        )
        cloud.start_spinning()
        name = math(r"1s", size=72).to_corner(UL)
        scene.play(FadeIn(name))
        scene.wait(2)

    with scene.say("Diese Grenzkugel enthält neunzig Prozent der Wahrscheinlichkeit."):
        rings = always_redraw(lambda: sphere_rings(cloud))
        value = math(r"P(r < 2{,}66\,a_0) = 90\,\%", size=44, color=DENSITY).to_edge(
            DOWN, buff=0.3
        )
        scene.play(FadeIn(rings), Write(value))
        scene.wait(3)

    rings.clear_updaters()
    scene.play(FadeOut(rings, value, name))
    scene.stage.clear()
    scene.stage.update(cloud=cloud, nucleus=nucleus)
