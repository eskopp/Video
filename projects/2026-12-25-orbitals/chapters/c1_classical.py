import numpy as np
from manim import *

from common import Graph, math, text
from style import *

TITLE = "Das klassische Atommodell und seine Grenzen"
RADIUS = 2.3


def build_nucleus():
    return Dot(radius=0.18, color=NUCLEUS)


def play(scene):
    nucleus = build_nucleus()
    orbit = Circle(radius=RADIUS, color=CLASSICAL, stroke_width=LINE)
    angle = ValueTracker(0)
    size = ValueTracker(RADIUS)

    def position():
        a = angle.get_value()
        return size.get_value() * np.array([np.cos(a), np.sin(a), 0])

    electron = always_redraw(
        lambda: Dot(position(), radius=0.14, color=ELECTRON),
    )
    scale = text(r"nicht maßstäblich", 30, CLASSICAL).to_corner(UL)

    hook = scene.body("3dz2", radius=2.5, yaw=0.5, axes=False)
    with scene.say(
        "So sehen Orbitale im Chemiebuch aus. Aber was zeigt diese Fläche "
        "eigentlich? Beginnen wir beim einfachsten Atom."
    ):
        hook.start_turning(0.45)
        scene.play(hook.change(opacity=1, radius=3.4), run_time=2)
        scene.wait(3)
    scene.play(hook.change(opacity=0, radius=0.3), run_time=1)
    scene.remove(hook)

    with scene.say(
        "Ein Wasserstoffatom ist das einfachste Atom: ein Proton und ein Elektron."
    ):
        scene.play(GrowFromCenter(nucleus), FadeIn(scale))
        scene.stage["nucleus"] = nucleus
        names = VGroup(
            text("Proton", color=NUCLEUS).next_to(nucleus, DOWN),
            text("Elektron", color=ELECTRON).next_to([RADIUS, 0, 0], RIGHT, buff=0.35),
        )
        scene.play(FadeIn(electron), FadeIn(names))
        scene.wait(1.5)
        scene.play(FadeOut(names))

    with scene.say(
        "Die naheliegende Vorstellung: Das Elektron umkreist den Kern wie ein Planet die Sonne."
    ):
        scene.play(Create(orbit), run_time=1.5)
        force = always_redraw(
            lambda: Arrow(
                position(),
                position() * (1 - 1.1 / size.get_value()),
                buff=0,
                color=TEXT,
                stroke_width=LINE,
            )
        )
        law = math(r"F = \frac{e^2}{4\pi\varepsilon_0 r^2}").to_edge(RIGHT, buff=0.6)
        scene.play(FadeIn(force), Write(law))
        scene.play(
            angle.animate.increment_value(1.5 * TAU), run_time=5, rate_func=linear
        )

    with scene.say(
        "Doch ein kreisendes Elektron wird ständig beschleunigt und müsste dabei Energie abstrahlen."
    ):
        scene.remove(orbit, force)
        scene.play(FadeOut(law), run_time=0.4)
        scene.add(orbit)
        for _ in range(5):
            wave = Circle(radius=0.2, color=DENSITY, stroke_width=LINE)
            wave.move_to(position())
            scene.play(
                wave.animate.scale(12).set_stroke(opacity=0),
                angle.animate.increment_value(TAU / 4),
                run_time=1.2,
                rate_func=linear,
            )
            scene.remove(wave)

    with scene.say(
        "Es würde in ungefähr zehn hoch minus elf Sekunden in den Kern stürzen. Atome sind aber stabil."
    ):
        start = angle.get_value()
        progress = ValueTracker(0)

        def spiral(p):
            a = start + 3.5 * TAU * p
            return (RADIUS + (0.18 - RADIUS) * p) * np.array([np.cos(a), np.sin(a), 0])

        trail = always_redraw(
            lambda: ParametricFunction(
                spiral,
                t_range=[0, max(progress.get_value(), 0.001), 0.004],
                color=WRONG,
                stroke_width=LINE,
            )
        )
        falling = always_redraw(
            lambda: Dot(spiral(progress.get_value()), radius=0.14, color=ELECTRON)
        )
        scene.remove(electron)
        scene.add(trail, falling)
        scene.play(FadeOut(orbit), run_time=0.4)
        scene.play(progress.animate.set_value(1), run_time=4.5, rate_func=linear)
        time = math(r"t \approx 1{,}6\cdot 10^{-11}\,\mathrm{s}", color=WRONG)
        scene.play(FadeIn(time.to_edge(RIGHT, buff=0.6)))

    trail.clear_updaters()
    falling.clear_updaters()
    scene.play(FadeOut(trail, falling, time), nucleus.animate.shift(LEFT * 3.5))

    graph = Graph(
        4,
        (-0.8, 1.2),
        5.8,
        4.0,
        (0.2, -2.7),
        "r/a_0",
        r"E\,/\,E_{\mathrm h}",
        [1, 2, 3],
    )
    size.set_value(2.3)
    fuzz = always_redraw(
        lambda: Circle(
            radius=size.get_value(), stroke_width=0, color=ELECTRON, fill_opacity=0.25
        ).move_to(nucleus)
    )
    with scene.say(
        "Die Rettung liegt in der Unschärferelation. Wer das Elektron einsperrt, erhöht seinen Impuls."
    ):
        relation = math(r"\Delta x\,\Delta p \ge \frac{\hbar}{2}").move_to([3, 0.5, 0])
        scene.play(FadeIn(fuzz), Write(relation))
        scene.play(size.animate.set_value(0.6), run_time=2.5)
        estimate = math(r"p \sim \frac{\hbar}{r}").next_to(relation, DOWN, buff=0.6)
        scene.play(Write(estimate))

    energy = math(
        r"E(r) \approx",
        r"\frac{\hbar^2}{2 m r^2}",
        r"-",
        r"\frac{e^2}{4\pi\varepsilon_0 r}",
    ).move_to([0, 3.2, 0])
    energy[1].set_color(ELECTRON)
    energy[3].set_color(NUCLEUS)
    with scene.say(
        "Die Bewegungsenergie wächst also, je enger der Raum ist. Die Anziehung zieht nach innen."
    ):
        scene.play(TransformFromCopy(estimate[0], energy[1]), FadeOut(relation))
        scene.play(FadeOut(estimate), FadeIn(energy[0], energy[2], energy[3]))
        scene.play(FadeIn(graph))
        kinetic = graph.curve(lambda r: 0.5 / r**2, ELECTRON, x_min=0.646)
        potential = graph.curve(lambda r: -1 / r, NUCLEUS, x_min=1.25)
        scene.play(Create(kinetic), Create(potential), run_time=2.5)

    def total(r):
        return 0.5 / r**2 - 1 / r

    with scene.say(
        "Die Summe hat ein Minimum, genau beim Bohrschen Radius. Deshalb kollabiert das Atom nicht."
    ):
        summed = graph.curve(total, x_min=0.362)
        scene.play(Create(summed), run_time=2)
        marker = always_redraw(
            lambda: Dot(
                graph.axes.c2p(size.get_value(), total(size.get_value())),
                radius=0.12,
                color=DENSITY,
            )
        )
        scene.play(FadeIn(marker))
        for value in (2.6, 0.55, 1):
            scene.play(size.animate.set_value(value), run_time=1.6)
        result = math(
            r"r = a_0,\quad E = -13{,}6\,\mathrm{eV}", size=40, color=DENSITY
        ).move_to(graph.axes.c2p(2.6, 0.75))
        scene.play(Write(result))

    with scene.say(
        "Das ist nur eine Abschätzung. Aber eine Bahn mit scharfem Ort und Impuls kann es nicht geben."
    ):
        scene.wait(1)
    scene.clear_except(nucleus)
    scene.play(nucleus.animate.move_to(ORIGIN))
