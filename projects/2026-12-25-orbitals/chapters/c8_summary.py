import numpy as np
from manim import *

from chapters.c7_nodes import build_cloud
from common import Cloud, math, text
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
    cloud = scene.take("cloud", build_cloud)
    nucleus = scene.take("nucleus", lambda: Dot(radius=0.12, color=NUCLEUS))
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
    clouds = []
    for orbital, x in GALLERY:
        n = int(orbital[0])
        item = Cloud.orbital(
            orbital, 0.55 + 0.2 * n, count=900, center=[x, ROWS[n] - 0.1, 0]
        )
        item.tilt = 0.35
        item.redraw()
        clouds.append(item)

    with scene.say(
        "Fassen wir zusammen. Das Elektron läuft auf keiner Bahn. Seinen Zustand "
        "beschreibt eine Wellenfunktion, ein Orbital."
    ):
        cloud.clear_updaters()
        scene.play(
            ReplacementTransform(cloud, clouds[-2]),
            FadeOut(nucleus, name),
            run_time=2,
        )

    with scene.say(
        "Geordnet nach den Quantenzahlen wird daraus eine Familie. Nach unten "
        "wachsen die Orbitale, nach rechts werden ihre Formen reicher."
    ):
        scene.play(FadeIn(rows, columns))
        others = [c for c in clouds if c is not clouds[-2]]
        scene.play(LaggedStart(*[FadeIn(c) for c in others], lag_ratio=0.3), run_time=4)
        scale = text(r"nicht maßstäblich", 28, CLASSICAL).to_corner(DR)
        scene.play(FadeIn(scale))
        for item in clouds:
            item.start_spinning(0.3)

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
    for item in clouds:
        item.clear_updaters()
    scene.play(*[FadeOut(m) for m in scene.mobjects], run_time=2)
