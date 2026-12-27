from common import *

TITLE = "Polarkoordinaten"
PHI0 = np.arctan2(POINT[1], POINT[0])


def play(scene):
    if "grid" not in scene.stage:
        scene.stage.update(grid=square_grid(), axes=plane_axes())
        scene.stage.update(dot=dot_at(*POINT[:2]), drop=legs(*POINT[:2]))
        scene.add(*scene.stage.values())
    grid, axes = scene.stage["grid"], scene.stage["axes"]
    sweep = ValueTracker(0.001)

    pointer, rings, fan = (f(0.001) for f in (sweep_arm, sweep_circles, sweep_spokes))
    with scene.say(
        "Dieselbe Ebene lässt sich auch ganz anders beschreiben. Vom Ursprung aus legen "
        "wir einen Strahl an und markieren auf ihm die Abstände eins bis vier."
    ):
        scene.play(
            scene.stage["drop"].animate.set_opacity(0.25),
            grid.animate.set_stroke(opacity=0.3),
            run_time=1.2,
        )
        scene.play(Create(pointer[0]), run_time=1.2)
        scene.play(
            LaggedStart(*[FadeIn(m, scale=3) for m in pointer[1:]]), run_time=1.2
        )

    grid.add_updater(
        lambda m: m.become(square_grid(sweep.get_value()).set_stroke(opacity=0.3))
    )
    pointer.add_updater(lambda m: m.become(sweep_arm(sweep.get_value())))
    rings.add_updater(lambda m: m.become(sweep_circles(sweep.get_value())))
    fan.add_updater(lambda m: m.become(sweep_spokes(sweep.get_value())))
    turning = always_redraw(lambda: angle_arc(sweep.get_value(), 0.45))
    scene.add(rings, fan, turning, pointer, scene.stage["dot"])
    with scene.say(
        "Dreht sich der Strahl, wächst der Winkel phi, und jede Marke zieht ihren Kreis. "
        "Aus dem Gitter aus Quadraten wird ein Gitter aus Kreisen und Strahlen."
    ):
        scene.play(sweep.animate.set_value(TAU), run_time=7, rate_func=smooth)
    for moving in (grid, pointer, rings, fan, turning):
        moving.clear_updaters()
    scene.remove(grid)

    # the cylinder returns under the new grid: its rim is the circle rho = 4
    solid = disk().set_opacity(0)
    scene.add(solid, axes, rings, fan, turning, pointer, scene.stage["dot"])
    with scene.say("Der äußerste Kreis ist genau der Rand unseres Zylinders."):
        scene.play(
            solid.animate.become(disk()), FadeOut(pointer, turning), run_time=1.5
        )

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
            (
                eq(r"\varphi", r"\text{ unbestimmt}", size=56)
                if rho.get_value() < 0.05
                else eq(
                    r"\varphi",
                    "=",
                    german(np.degrees(phi.get_value() % TAU), 0),
                    r"^\circ",
                    size=56,
                )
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
    scene.stage.update(fan=fan, rings=rings, ray=ray, arc=arc, dot=dot, drop=drop)
