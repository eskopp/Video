from common import *
from chapters.c5_space import VIEW, point_with_drops

TITLE = "Zylinderkoordinaten"
PHI0 = np.arctan2(POINT[1], POINT[0])


def mantle(camera, rho):
    """A coaxial tube: two rings and translucent strips between them."""
    turn = np.linspace(0, TAU, 49)
    strips = VGroup()
    for a, b in zip(turn[:-1], turn[1:]):
        corners = [
            (rho * np.cos(t), rho * np.sin(t), z)
            for t, z in ((a, -H / 2), (b, -H / 2), (b, H / 2), (a, H / 2))
        ]
        strip = Polygon(*camera(corners), stroke_width=0)
        strips.add(strip.set_fill(RHO, 0.22))
    rings = VGroup(
        *[
            path(
                camera(
                    np.column_stack(
                        [rho * np.cos(turn), rho * np.sin(turn), np.full(49, z)]
                    )
                ),
                RHO,
                4,
            )
            for z in (-H / 2, H / 2)
        ]
    )
    return VGroup(strips, rings)


def half_plane(camera, phi, reach=4.6):
    x, y, t = reach * np.cos(phi), reach * np.sin(phi), H / 2
    return camera.sheet([(0, 0, -t), (x, y, -t), (x, y, t), (0, 0, t)], PHI, 0.32)


def level(camera, z, rho=4.0):
    turn = np.linspace(0, TAU, 72)
    ring = np.column_stack([rho * np.cos(turn), rho * np.sin(turn), np.full(72, z)])
    return camera.sheet(ring, COORD_Z, 0.3)


def play(scene):
    camera = Camera3D(*VIEW)
    if "solid3" not in scene.stage:
        scene.stage.update(solid3=camera.cylinder(0.38), axes3=camera.axes())
        scene.stage.update(dot3=point_with_drops(camera, *POINT))
        scene.add(*scene.stage.values())
    rho, phi, z = ValueTracker(3), ValueTracker(PHI0), ValueTracker(POINT[2])

    def place():
        return (*polar_to_cartesian(rho.get_value(), phi.get_value()), z.get_value())

    def marker():
        x, y, height = place()
        foot, tip = camera.point(x, y, 0), camera.point(x, y, height)
        return VGroup(
            camera.line((0, 0, 0), (x, y, 0), RHO, 8),
            DashedLine(foot, tip, color=COORD_Z, stroke_width=5),
            Dot(tip, radius=0.11),
            eq("P", size=40).next_to(tip, UL, buff=0.08),
        )

    dot = always_redraw(marker)
    readout = always_redraw(
        lambda: column(
            eq(
                "P",
                "=",
                "(",
                r"\rho",
                ",",
                r"\;",
                r"\varphi",
                ",",
                r"\;",
                "z",
                ")",
                size=48,
            ),
            eq(r"\rho", "=", german(rho.get_value()), size=50),
            eq(
                r"\varphi",
                "=",
                german(np.degrees(phi.get_value()), 0),
                r"^\circ",
                size=50,
            ),
            eq("z", "=", german(z.get_value()), size=50),
            top=2.6,
            buff=0.35,
        )
    )
    with scene.say(
        "Für den Zylinder sind diese Ebenen unpraktisch. Wir übernehmen stattdessen rho "
        "und phi aus der Grundfläche und behalten z."
    ):
        scene.play(ReplacementTransform(scene.stage["dot3"], dot), run_time=1.2)
        scene.play(FadeIn(readout), run_time=0.8)

    tube = always_redraw(lambda: mantle(camera, rho.get_value()))
    with scene.say("rho konstant ist ein Zylindermantel um die z-Achse."):
        scene.play(FadeIn(tube), run_time=1.2)
        scene.play(rho.animate.set_value(1.5), run_time=1.3)
        scene.play(rho.animate.set_value(3), run_time=1.3)

    wing = always_redraw(lambda: half_plane(camera, phi.get_value()))
    with scene.say("phi konstant ist eine Halbebene, die an der z-Achse beginnt."):
        scene.play(FadeIn(wing), run_time=1.2)
        scene.play(phi.animate.set_value(PHI0 + 1.6), run_time=1.5)
        scene.play(phi.animate.set_value(PHI0), run_time=1.5)

    plate = always_redraw(lambda: level(camera, z.get_value()))
    with scene.say(
        "Und z konstant ist wieder eine waagerechte Ebene. Die drei Flächen treffen sich "
        "in P."
    ):
        scene.play(FadeIn(plate), run_time=1.2)
        scene.play(z.animate.set_value(-1.2), run_time=1.2)
        scene.play(z.animate.set_value(POINT[2]), run_time=1.2)

    for moving in (dot, tube, wing, plate):
        moving.clear_updaters()
    there = column(
        eq("x", "=", r"\rho", r"\cos", r"\varphi", size=46),
        eq("y", "=", r"\rho", r"\sin", r"\varphi", size=46),
        eq("z", "=", "z", size=46),
        top=2.8,
        buff=0.3,
    )
    back = column(
        eq(r"\rho", "=", r"\sqrt{", "x^2", "+", "y^2", "}", size=46),
        eq(r"\varphi", "=", r"\operatorname{atan2}(", "y", ",\\,", "x", ")", size=46),
        eq("z", "=", "z", size=46),
        top=-0.4,
        buff=0.3,
    )
    with scene.say(
        "Die Umrechnung kennen wir schon. x und y folgen wie in der Ebene, und z bleibt, "
        "wie es ist. Zurück genauso."
    ):
        scene.play(FadeOut(readout, tube, wing, plate), run_time=0.8)
        scene.play(FadeIn(there), run_time=1.2)
        scene.wait(2)
        scene.play(FadeIn(back), run_time=1.2)

    bounds = column(
        eq("0", r"\le", r"\rho", r"\le", "R", size=58),
        eq(r"|", "z", r"|", r"\le", r"\tfrac{h}{2}", size=58),
        eq(r"\varphi", r"\text{ beliebig}", size=46),
        top=2.4,
    )
    old = column(
        words("kartesisch:", 32, MUTED),
        eq(
            "x^2",
            "+",
            "y^2",
            r"\le",
            "R^2",
            ",\\ ",
            r"|",
            "z",
            r"|",
            r"\le",
            r"\tfrac{h}{2}",
            size=40,
        ),
        top=-1.4,
        buff=0.25,
    )
    with scene.say(
        "Der Zylinder selbst ist jetzt denkbar einfach beschrieben: rho höchstens R, z "
        "höchstens die halbe Höhe nach oben und unten, phi beliebig."
    ):
        scene.play(FadeOut(there, back, dot), run_time=0.8)
        opacity = scene.stage["solid3"]
        scene.play(opacity.animate.become(camera.cylinder(0.85)), run_time=1.2)
        for row in bounds:
            scene.play(FadeIn(row, shift=0.2 * UP), run_time=0.8)
    with scene.say(
        "Kartesisch müsste man den Kreis über x Quadrat plus y Quadrat ausdrücken."
    ):
        scene.play(FadeIn(old), run_time=1)

    scene.play(FadeOut(bounds, old), run_time=0.8)
    scene.stage.pop("dot3", None)
