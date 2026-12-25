import numpy as np
from manim import *

from body import OrbitalBody
from chapters.c7_nodes import build_body
from common import math, text
from style import *

TITLE = "Zusammenfassung"
ROWS = {1: 2.55, 2: 0.55, 3: -1.65}
GALLERY = [
    ("1s", -3.9),
    ("2s", -3.9),
    ("2pz", -0.9),
    ("3s", -3.9),
    ("3pz", -0.9),
    ("3dz2", 2.1),
]


def play(scene):
    body = scene.take("body", build_body)
    nucleus = scene.take("nucleus", lambda: Dot(radius=0.1, color=NUCLEUS))
    name = scene.take("name", lambda: math("3p_z", size=80).to_corner(UL))

    columns = VGroup(
        *[
            math(rf"l = {l}\;({letter})", size=40).move_to([x, 3.65, 0])
            for l, letter, x in ((0, "s", -3.9), (1, "p", -0.9), (2, "d", 2.1))
        ]
    )
    rows = VGroup(
        *[math(f"n = {n}", size=40).move_to([-6.2, y, 0]) for n, y in ROWS.items()]
    )
    energies = VGroup(
        *[
            math(value, size=38, color=DENSITY).move_to([5.3, ROWS[n], 0])
            for n, value in (
                (1, r"-13{,}6\,\mathrm{eV}"),
                (2, r"-3{,}4\,\mathrm{eV}"),
                (3, r"-1{,}5\,\mathrm{eV}"),
            )
        ]
    )
    bodies = [
        OrbitalBody(
            orbital,
            radius=0.55 + 0.2 * int(orbital[0]),
            center=[x, ROWS[int(orbital[0])] - 0.1, 0],
            axes=False,
            points=48,
        )
        for orbital, x in GALLERY
    ]
    for item in bodies:
        item.opacity = 0

    with scene.say(
        "Fassen wir zusammen. Das Elektron läuft auf keiner Bahn. Seinen Zustand beschreibt eine Wellenfunktion, ein Orbital."
    ):
        scene.play(FadeOut(body, nucleus, name), run_time=1.5)
        scene.remove(body)
        scene.add(*bodies)
        scene.play(bodies[-2].change(opacity=1))

    with scene.say(
        "Geordnet nach den Quantenzahlen wird daraus eine Familie. Nach unten "
        "wachsen die Orbitale, nach rechts werden ihre Formen reicher."
    ):
        scene.play(FadeIn(rows, columns))
        others = [b for b in bodies if b is not bodies[-2]]
        scene.play(
            LaggedStart(*[b.change(opacity=1) for b in others], lag_ratio=0.3),
            run_time=4,
        )
        scale = text(r"nicht maßstäblich", 28, CLASSICAL).to_corner(DR)
        scene.play(FadeIn(scale))
        for item in bodies:
            item.start_turning(0.3)

    with scene.say(
        "Im Wasserstoffatom hängt die Energie nur von n ab. In Atomen mit mehreren "
        "Elektronen spalten s, p und d auf, und genau das prägt das Periodensystem."
    ):
        scene.play(Write(energies), run_time=2.5)

    with scene.say(
        "Das Betragsquadrat der Wellenfunktion sagt uns, wo Messungen das Elektron "
        "finden. Nicht, wie es dorthin gekommen ist."
    ):
        final = math(r"dP = |\psi|^2\, dV", size=52).to_edge(DOWN, buff=0.15)
        final.set_x(2.1)
        scene.play(Write(final))
        scene.wait(2)
    scene.wait(1.5)
    for item in bodies:
        item.clear_updaters()
    scene.play(*[FadeOut(m) for m in scene.mobjects], run_time=2)
