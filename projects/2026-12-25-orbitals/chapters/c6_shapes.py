import numpy as np
from manim import *

from chapters.c5_radial import build_cloud
from common import Cloud, math, text
from style import *

TITLE = "s-, p- und d-Orbitale"


def axis_cross(cloud):
    group = VGroup()
    for direction, name in zip(np.eye(3), "xyz"):
        end = direction * cloud.extent * 1.1
        start, stop = cloud.project([-end, end])
        group.add(Line(start, stop, color=CLASSICAL, stroke_width=THIN))
        group.add(math(name, size=36, color=CLASSICAL).move_to(stop * 1.08))
    return group


def play(scene):
    cloud = scene.take("cloud", build_cloud)
    nucleus = scene.take("nucleus", lambda: Dot(radius=0.12, color=NUCLEUS))
    name = math(r"1s", size=80).to_corner(UL)

    def show(orbital, radius=3.0, run_time=2.0, tilt=0.4):
        nonlocal name
        label = orbital[:2] + ("_{%s}" % orbital[2:] if orbital[2:] else "")
        label = label.replace("x2y2", "x^2-y^2").replace("z2", "z^2")
        new = math(label, size=80).to_corner(UL)
        cloud.clear_updaters()
        cloud.yaw %= TAU
        scene.play(
            cloud.morph(orbital, radius, yaw=0.5, tilt=tilt),
            ReplacementTransform(name, new),
            run_time=run_time,
        )
        name = new
        cloud.start_swaying()

    numbers = math(
        r"\psi_{nlm}(r,\theta,\varphi) = R_{nl}(r)\cdot Y_l^m(\theta,\varphi)", size=46
    ).to_edge(DOWN, buff=0.35)
    with scene.say(
        "Die Gleichung hat viele weitere Lösungen, jede mit drei Quantenzahlen, in Abstands- und Richtungsteil."
    ):
        scene.play(FadeIn(name), Write(numbers))
        scene.wait(2)

    with scene.say(
        "Die Hauptquantenzahl n bestimmt die Größe. Zwei s ist kugelförmig wie eins s, aber größer."
    ):
        show("2s")
    scene.play(FadeOut(numbers))

    cross = always_redraw(lambda: axis_cross(cloud))
    legend = VGroup(
        math(r"\psi > 0", size=44, color=PHASE_PLUS),
        math(r"\psi < 0", size=44, color=PHASE_MINUS),
    ).arrange(DOWN)
    legend.to_corner(UR)
    with scene.say(
        "Mit l gleich eins entstehen die p Orbitale. Die Farben zeigen das Vorzeichen von Psi, nicht die Ladung."
    ):
        show("2pz")
        scene.play(FadeIn(cross, legend))

    with scene.say("Es gibt drei davon, entlang der x, y und z Achse."):
        show("2px")
        scene.wait(1)
        show("2py", tilt=0.9)
        scene.wait(1)

    with scene.say(
        "Bei l gleich zwei gibt es fünf d Orbitale. Vier davon haben vier Lappen."
    ):
        show("3dxy", tilt=0.9)
        scene.wait(0.5)
        show("3dxz", tilt=0.35)
        scene.wait(0.5)
        show("3dyz")
        scene.wait(0.5)
        show("3dx2y2", tilt=0.9)

    with scene.say("Das fünfte hat zwei Lappen und einen Ring."):
        show("3dz2", tilt=0.35)
        scene.wait(2)

    with scene.say(
        "Die glatten Formen aus Lehrbüchern sind Grenzflächen um genau solche Wolken."
    ):
        scene.wait(2)

    cross.clear_updaters()
    scene.play(FadeOut(legend, cross))
    scene.stage.update(cloud=cloud, nucleus=nucleus, name=name)
