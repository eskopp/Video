import numpy as np
from manim import *

from common import Cloud, Graph, math, text
from physics import RADIAL
from style import *

TITLE = "Radiale und winkelabhängige Knoten"
CENTER = np.array([-3.6, 0.2, 0])


def build_cloud():
    cloud = Cloud.orbital("3dz2", 3.0)
    cloud.tilt = 0.35
    cloud.start_spinning()
    return cloud


def play(scene):
    cloud = scene.take("cloud", build_cloud)
    nucleus = scene.take("nucleus", lambda: Dot(radius=0.12, color=NUCLEUS))
    name = scene.take("name", lambda: math("3d_{z^2}", size=80).to_corner(UL))

    def show(orbital, label, **view):
        nonlocal name
        new = math(label, size=80).to_corner(UL)
        cloud.clear_updaters()
        scene.play(
            cloud.morph(orbital, 3.0, **view),
            ReplacementTransform(name, new),
            run_time=1.8,
        )
        name = new

    def radial_graph(shell, x_max, ticks):
        peak = max(abs(RADIAL[shell](x)) for x in np.linspace(1, x_max, 200))
        graph = Graph(
            x_max, (-1.2, 1.2), 5.3, 4.2, (0.6, -2.3), "r/a_0", r"R_{nl}(r)", ticks
        )

        def radial(x):
            return float(RADIAL[shell](x) / peak)

        start = next(x for x in np.linspace(0.001, x_max, 4000) if radial(x) <= 1.2)
        return graph, graph.curve(radial, ELECTRON, x_min=start)

    def node_dots(graph, radii):
        return VGroup(
            *[Dot(graph.axes.c2p(r, 0), radius=0.13, color=DENSITY) for r in radii]
        )

    def node_circles(radii):
        scale = cloud.radius / cloud.extent
        return VGroup(
            *[
                DashedVMobject(
                    Circle(radius=r * scale, color=DENSITY, stroke_width=LINE),
                    num_dashes=30,
                ).move_to(CENTER)
                for r in radii
            ]
        )

    graph, curve = radial_graph("2s", 14, [2, 6, 10])
    with scene.say(
        "Stellen, an denen eine Welle null ist, heißen Knoten. Im Raum sind das Flächen."
    ):
        cloud.clear_updaters()
        cloud.yaw %= TAU
        scene.play(cloud.change(center_point=CENTER), nucleus.animate.move_to(CENTER))
        show("2s", "2s", tilt=0, yaw=0)

    # A projection would hide the node, so show only a thin slice.
    def slice_of(orbital):
        xyz, signs, extent = Cloud.data(orbital, 60000)
        thin = np.abs(xyz[:, 1]) < extent * 0.04
        return xyz[thin][:2400], signs[thin][:2400], extent

    def cut(orbital, label):
        nonlocal name
        xyz, signs, extent = slice_of(orbital)
        xyz = np.resize(xyz, cloud.xyz.shape)
        signs = np.resize(signs, len(cloud.xyz))
        new = math(label, size=80).to_corner(UL)
        scene.play(
            cloud.change(
                xyz=xyz, rgb=Cloud.colors(signs), extent=extent, tilt=0, yaw=0
            ),
            ReplacementTransform(name, new),
            run_time=1.8,
        )
        name = new

    note = text(r"Schnitt durch den Kern", 32, CLASSICAL).to_edge(DOWN, buff=0.3)
    with scene.say(
        "Im Schnitt durch zwei s liegt zwischen positiv und negativ eine Kugelschale."
    ):
        cut("2s", "2s")
        scene.play(FadeIn(note, graph), Create(curve))
        dots = node_dots(graph, [2])
        circles = node_circles([2])
        scene.play(Create(circles), FadeIn(dots))

    with scene.say("Das ist ein radialer Knoten. Drei s hat schon zwei davon."):
        scene.wait(2)
        scene.play(FadeOut(circles, dots, graph, curve))
        graph, curve = radial_graph("3s", 20, [2, 7, 14])
        cut("3s", "3s")
        scene.play(FadeIn(graph), Create(curve))
        radii = [(9 - 3 * np.sqrt(3)) / 2, (9 + 3 * np.sqrt(3)) / 2]
        dots = node_dots(graph, radii)
        circles = node_circles(radii)
        scene.play(Create(circles), FadeIn(dots))

    def plane(direction):
        d = np.array(direction) * 3.2
        return DashedLine(CENTER - d, CENTER + d, color=DENSITY, stroke_width=LINE + 1)

    with scene.say(
        "Die zweite Art steckt im Richtungsteil: zwei p hat eine Knotenebene."
    ):
        scene.play(FadeOut(circles, dots, graph, curve))
        cut("2pz", "2p_z")
        nodal = plane(RIGHT)
        kind = text(r"1 Knotenebene", 40, DENSITY).move_to([3.4, 0, 0])
        scene.play(Create(nodal), FadeIn(kind))

    with scene.say("d x z hat zwei Ebenen, d z Quadrat stattdessen zwei Kegelflächen."):
        scene.play(FadeOut(nodal, kind))
        cut("3dxz", "3d_{xz}")
        nodal = VGroup(plane(RIGHT), plane(UP))
        kind = text(r"2 Knotenebenen", 40, DENSITY).move_to([3.4, 0, 0])
        scene.play(Create(nodal), FadeIn(kind))
        scene.wait(1.5)
        scene.play(FadeOut(nodal, kind))
        cut("3dz2", "3d_{z^2}")
        theta = np.arccos(1 / np.sqrt(3))
        nodal = VGroup(
            plane([np.sin(theta), np.cos(theta), 0]),
            plane([-np.sin(theta), np.cos(theta), 0]),
        )
        kind = text(r"2 Kegel, $54{,}7^\circ$ zur $z$-Achse", 40, DENSITY)
        kind.move_to([3.6, 0, 0])
        scene.play(Create(nodal), FadeIn(kind))

    rule = math(
        r"\underbrace{n-l-1}_{\text{radial}}",
        r"+",
        r"\underbrace{l}_{\text{Winkel}}",
        r"=",
        r"\underbrace{n-1}_{\text{gesamt}}",
        size=48,
    )
    rule.move_to([3.5, 0.4, 0])
    with scene.say(
        "Die Regel: n minus l minus eins radiale Knoten und l winkelabhängige, zusammen n minus eins."
    ):
        scene.play(FadeOut(nodal, kind, note))
        scene.play(Write(rule), run_time=2.5)

    example = math(
        r"3p:\quad 1 \text{ Kugel } (r = 6a_0) + 1 \text{ Ebene} = 2",
        size=42,
        color=DENSITY,
    ).move_to([3.6, -1.8, 0])
    with scene.say("Beim drei p Orbital sind das eine Kugelschale und eine Ebene."):
        cut("3pz", "3p_z")
        marks = VGroup(node_circles([6]), plane(RIGHT))
        scene.play(Create(marks), Write(example))
        scene.wait(1)

    scene.play(FadeOut(marks, rule, example))
    scene.stage.update(cloud=cloud, nucleus=nucleus, name=name)
