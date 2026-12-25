import numpy as np
from manim import *

from chapters.c5_radial import build_body
from common import math, text
from style import *

TITLE = "s-, p-, d- und f-Orbitale"
RADIUS = 3.3

LABELS = {
    "1s": "1s",
    "2s": "2s",
    "2px": "2p_x",
    "2py": "2p_y",
    "2pz": "2p_z",
    "3dxy": "3d_{xy}",
    "3dxz": "3d_{xz}",
    "3dyz": "3d_{yz}",
    "3dx2y2": "3d_{x^2-y^2}",
    "3dz2": "3d_{z^2}",
    "4fz3": "4f_{z^3}",
    "4fxz2": "4f_{xz^2}",
    "4fyz2": "4f_{yz^2}",
    "4fzx2y2": "4f_{z(x^2-y^2)}",
    "4fxyz": "4f_{xyz}",
    "4fx3": "4f_{x(x^2-3y^2)}",
    "4fy3": "4f_{y(3x^2-y^2)}",
}


def camera_ride(body):
    """A slow swing around the orbital that keeps the axes recognisable."""
    clock = [0.0]
    yaw, tilt = body.yaw, body.tilt

    def ride(mobject, dt):
        clock[0] += dt
        mobject.yaw = yaw + 0.7 * np.sin(0.6 * clock[0])
        mobject.tilt = tilt + 0.15 * np.sin(0.4 * clock[0])

    body.add_updater(ride)


def play(scene):
    body = scene.take("body", build_body)
    names = scene.take("names", body.axis_names)
    name = scene.take("name", lambda: math("1s", size=80).to_corner(UL))

    def show(orbital, run_time=1.2, start_radius=2.4):
        nonlocal body, names, name
        new = scene.body(orbital, radius=start_radius, yaw=0.5, tilt=0.4)
        new_names = new.axis_names()
        label = math(LABELS[orbital], size=80).to_corner(UL)
        body.clear_updaters()
        names.clear_updaters()
        scene.play(
            body.change(opacity=0, radius=body.radius * 0.8),
            FadeOut(names, name),
            run_time=run_time * 0.35,
        )
        scene.play(
            new.change(opacity=1, radius=RADIUS),
            FadeIn(label),
            run_time=run_time * 0.65,
        )
        scene.remove(body)
        scene.add(new_names)
        body, names, name = new, new_names, label
        camera_ride(body)

    numbers = math(
        r"\psi_{nlm}(r,\theta,\varphi) = R_{nl}(r)\cdot Y_l^m(\theta,\varphi)", size=46
    ).to_edge(DOWN, buff=0.25)
    with scene.say(
        "Die Gleichung hat viele weitere Lösungen, jede mit drei Quantenzahlen, "
        "in Abstands- und Richtungsteil."
    ):
        body.clear_updaters()
        scene.play(body.change(radius=2.4), Write(numbers))
        camera_ride(body)
        scene.wait(2)
    scene.play(FadeOut(numbers))

    legend = VGroup(
        math(r"\psi > 0", size=44, color=PHASE_PLUS),
        math(r"\psi < 0", size=44, color=PHASE_MINUS),
    ).arrange(DOWN)
    legend.to_corner(UR)
    with scene.say(
        "Die Hauptquantenzahl n bestimmt die Größe. Zwei s ist wie eins s eine "
        "Kugel, aber viel größer. Innen verbirgt sich eine zweite Schale."
    ):
        show("2s", run_time=2.5, start_radius=1.0)
        scene.wait(2)

    with scene.say(
        "Mit l gleich eins entstehen die p Orbitale, geformt wie Hanteln. Die "
        "Farben zeigen das Vorzeichen der Wellenfunktion, nicht die Ladung."
    ):
        scene.play(FadeIn(legend))
        show("2pz")
        scene.wait(3)

    with scene.say("Es gibt drei davon, entlang der x, y und z Achse."):
        show("2px")
        scene.wait(1)
        show("2py")
        scene.wait(1.5)

    with scene.say(
        "Bei l gleich zwei gibt es fünf d Orbitale. Vier davon sehen aus wie "
        "vierblättrige Kleeblätter."
    ):
        for orbital in ("3dxy", "3dxz", "3dyz", "3dx2y2"):
            show(orbital)
            scene.wait(0.8)

    with scene.say(
        "Das fünfte hat zwei Lappen entlang der z Achse und einen Ring in der Mitte."
    ):
        show("3dz2", run_time=1.8)
        scene.wait(4)

    with scene.say(
        "Bei l gleich drei folgen sieben f Orbitale. Sie haben noch mehr Lappen "
        "und Ringe und prägen die Chemie der Lanthanoide und Actinoide."
    ):
        for orbital in ("4fz3", "4fxz2", "4fyz2", "4fzx2y2", "4fxyz", "4fx3", "4fy3"):
            show(orbital, run_time=0.9)
            scene.wait(1)

    body.clear_updaters()
    names.clear_updaters()
    scene.play(FadeOut(legend, names))
    scene.stage.update(body=body, name=name)
