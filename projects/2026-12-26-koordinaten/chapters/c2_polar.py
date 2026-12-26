from common import *

TITLE = "Polarkoordinaten"
PHI0 = np.arctan2(POINT[1], POINT[0])


def play(scene):
    if "solid" not in scene.stage:
        scene.stage.update(solid=disk(), axes=plane_axes(), upright=uprights(0))
        scene.stage.update(
            level=levels(), dot=dot_at(*POINT[:2]), drop=legs(*POINT[:2])
        )
        scene.add(*scene.stage.values())
    upright, level = scene.stage["upright"], scene.stage["level"]

    with scene.say(
        "Dieselbe Fläche lässt sich auch anders ordnen. Aus den senkrechten Linien "
        "werden Kreise um den Ursprung,"
    ):
        scene.play(
            UpdateFromAlphaFunc(upright, lambda m, a: m.become(uprights(a))),
            FadeOut(level),
            scene.stage["drop"].animate.set_opacity(0.35),
            run_time=3,
        )
    fan = rays(0)
    with scene.say("und vom Ursprung gehen Strahlen aus."):
        scene.play(UpdateFromAlphaFunc(fan, lambda m, a: m.become(rays(a))), run_time=2)

    rho, phi = ValueTracker(3), ValueTracker(PHI0)

    def place():
        return polar_to_cartesian(rho.get_value(), phi.get_value())

    scene.remove(scene.stage["dot"], scene.stage["drop"])
    drop = always_redraw(lambda: legs(*place()).set_opacity(0.35))
    ray = always_redraw(lambda: radius_arrow(rho.get_value(), phi.get_value()))
    arc = always_redraw(lambda: angle_arc(phi.get_value()))
    dot = always_redraw(lambda: dot_at(*place()))
    scene.add(drop, dot)
    readout = always_redraw(
        lambda: column(
            eq("P", "=", "(", r"\rho", ",", r"\;", r"\varphi", ")", size=50),
            eq(r"\rho", "=", german(rho.get_value()), size=56),
            eq(
                r"\varphi",
                "=",
                german(np.degrees(phi.get_value()), 0),
                r"^\circ",
                size=56,
            ),
            top=2.0,
        )
    )
    with scene.say(
        "Jetzt beschreiben wir P durch seinen Abstand rho vom Ursprung und durch den "
        "Winkel phi, gemessen von der x-Achse gegen den Uhrzeigersinn."
    ):
        scene.play(Create(ray), FadeIn(readout), run_time=1.5)
        scene.play(Create(arc), run_time=1.5)

    with scene.say("Bleibt rho fest und phi wächst, läuft der Punkt auf einem Kreis."):
        scene.play(phi.animate.set_value(np.radians(160)), run_time=2.2)
        scene.play(phi.animate.set_value(PHI0), run_time=1.6)

    with scene.say("Bleibt phi fest und rho wächst, läuft er auf einem Strahl."):
        for value in (1, 4, 3):
            scene.play(rho.animate.set_value(value), run_time=1.1)

    note = column(
        eq(r"\rho", "=", "0", ":"),
        words(r"$\varphi$ ist unbestimmt", 36),
        top=-1.2,
        buff=0.25,
    )
    with scene.say(
        "Eine Ausnahme ist der Ursprung. Dort ist rho null, und jeder Winkel beschreibt "
        "denselben Punkt."
    ):
        scene.play(rho.animate.set_value(0.001), run_time=1.2)
        scene.play(
            phi.animate.set_value(PHI0 + TAU - 0.001), FadeIn(note), run_time=2.5
        )
        phi.set_value(PHI0)
        scene.play(rho.animate.set_value(3), run_time=1.2)

    for moving in (drop, ray, arc, dot):
        moving.clear_updaters()
    scene.play(FadeOut(note, readout), run_time=0.6)
    scene.stage.update(fan=fan, ray=ray, arc=arc, dot=dot, drop=drop)
